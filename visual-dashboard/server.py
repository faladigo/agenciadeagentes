import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import uuid
import webbrowser
import socket
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent
COLLECTIONS_PATH = BASE_DIR / "collections.json"
DEFAULT_PORT = 8765
MONITOR_ONLY = True

GUIDE_CANDIDATES = [
    REPO_ROOT / "GUIA-AGENCIA-CODEX-PTBR.md",
    REPO_ROOT / "GUIA-AGENCIA-CLAUDE-PTBR.md",
]
AGENTS_INSTALL_PATHS = {
    "codex": Path.home() / ".codex" / "agents",
    "claude": Path.home() / ".claude" / "agents",
}
CLI_BACKENDS = [
    {
        "id": "codex",
        "label": "Codex CLI",
        "env_var": "CODEX_EXE",
        "candidates": ["codex.exe", "codex"],
    },
    {
        "id": "claude",
        "label": "Claude Code",
        "env_var": "CLAUDE_EXE",
        "candidates": ["claude.exe", "claude"],
    },
]

OPENCLAW_CLI_CANDIDATES = [
    REPO_ROOT / "openclaw.bat",
    "openclaw",
]

DIVISION_META = {
    "engineering": {"label": "Engenharia", "focus": "Codigo, arquitetura e implementacao"},
    "design": {"label": "Design", "focus": "UX, UI, marca e experiencia"},
    "paid-media": {"label": "Midia paga", "focus": "Campanhas, tracking e performance"},
    "sales": {"label": "Vendas", "focus": "Prospeccao, discovery e propostas"},
    "marketing": {"label": "Marketing", "focus": "Conteudo, social, SEO e crescimento"},
    "product": {"label": "Produto", "focus": "Roadmap, feedback e priorizacao"},
    "project-management": {"label": "Gestao de projetos", "focus": "Escopo, planejamento e execucao"},
    "testing": {"label": "Qualidade", "focus": "QA, evidencias, performance e acessibilidade"},
    "support": {"label": "Suporte", "focus": "Operacao, compliance e relatorios"},
    "spatial-computing": {"label": "Computacao espacial", "focus": "XR, visionOS e interfaces imersivas"},
    "specialized": {"label": "Especializados", "focus": "Casos raros e orquestracao"},
    "game-development": {"label": "Jogos", "focus": "Game design, engines e multiplayer"},
    "academic": {"label": "Academico", "focus": "Analise academica e pesquisa"},
}

AGENT_FOLDERS = list(DIVISION_META.keys())
ACTIVITY_LOCK = threading.Lock()
ACTIVE_RUNS: dict[str, dict] = {}
AGENT_ACTIVITY: dict[str, dict] = {}


def parse_frontmatter(path: Path) -> dict | None:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        return None

    data = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"')
    return data


def build_agent_catalog() -> list[dict]:
    agents: list[dict] = []
    for folder in AGENT_FOLDERS:
        source = REPO_ROOT / folder
        if not source.exists():
            continue
        for file_path in sorted(source.rglob("*.md")):
            frontmatter = parse_frontmatter(file_path)
            if not frontmatter:
                continue
            agents.append(
                {
                    "name": frontmatter.get("name", file_path.stem),
                    "description": frontmatter.get("description", ""),
                    "division": folder,
                    "division_label": DIVISION_META[folder]["label"],
                    "focus": DIVISION_META[folder]["focus"],
                    "relative_path": file_path.relative_to(REPO_ROOT).as_posix(),
                    "file_name": file_path.name,
                }
            )
    return agents


def load_collections() -> list[dict]:
    if not COLLECTIONS_PATH.exists():
        return []
    return json.loads(COLLECTIONS_PATH.read_text(encoding="utf-8"))


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def preview_text(value: str, limit: int = 180) -> str:
    clean = " ".join((value or "").split())
    if len(clean) <= limit:
        return clean
    return clean[: limit - 3] + "..."


def mode_label(mode: str) -> str:
    mapping = {
        "quick_query": "Consulta rapida",
        "terminal_session": "Sessao no terminal",
    }
    return mapping.get(mode, mode)


def empty_agent_activity(agent_name: str) -> dict:
    return {
        "name": agent_name,
        "status": "idle",
        "status_label": "Parado",
        "active_count": 0,
        "active_modes": [],
        "mode_label": "Parado",
        "current_workdir": "",
        "current_request_preview": "",
        "started_at": None,
        "updated_at": None,
        "last_completed_at": None,
        "last_message": "Ainda nao usado pelo painel.",
        "last_result_preview": "",
        "last_returncode": None,
        "last_run_mode": None,
        "launches": 0,
        "active_pids": [],
    }


def initialize_agent_activity(agents: list[dict]) -> None:
    with ACTIVITY_LOCK:
        for agent in agents:
            AGENT_ACTIVITY[agent["name"]] = empty_agent_activity(agent["name"])


def copy_to_clipboard(value: str) -> None:
    copy_script = f"Set-Clipboard -Value '{powershell_escape(value)}'"
    subprocess.run(
        ["powershell", "-NoProfile", "-Command", copy_script],
        capture_output=True,
        text=True,
        timeout=30,
        shell=False,
        check=True,
    )


def rebuild_agent_state(agent_name: str) -> None:
    state = AGENT_ACTIVITY[agent_name]
    active_runs = [run for run in ACTIVE_RUNS.values() if run["agent_name"] == agent_name]
    state["active_count"] = len(active_runs)
    state["active_modes"] = sorted({run["mode"] for run in active_runs})
    state["active_pids"] = [run["pid"] for run in active_runs if run.get("pid")]

    if active_runs:
        latest_run = sorted(active_runs, key=lambda item: item["started_at"], reverse=True)[0]
        state["status"] = "working"
        state["status_label"] = "Trabalhando"
        state["mode_label"] = ", ".join(mode_label(mode) for mode in state["active_modes"])
        state["current_workdir"] = latest_run["workdir"]
        state["current_request_preview"] = latest_run["request_preview"]
        state["started_at"] = latest_run["started_at"]
        state["updated_at"] = now_iso()
        state["last_message"] = f"Ativo em {mode_label(latest_run['mode']).lower()}."
    else:
        state["mode_label"] = "Parado"
        state["current_workdir"] = ""
        state["current_request_preview"] = ""
        state["started_at"] = None
        state["active_pids"] = []
        if state["status"] == "working":
            state["status"] = "idle"
            state["status_label"] = "Parado"


def start_agent_run(agent_name: str, mode: str, workdir: str, request_text: str, pid: int | None = None, process=None) -> str:
    run_id = uuid.uuid4().hex
    with ACTIVITY_LOCK:
        if agent_name not in AGENT_ACTIVITY:
            AGENT_ACTIVITY[agent_name] = empty_agent_activity(agent_name)
        ACTIVE_RUNS[run_id] = {
            "run_id": run_id,
            "agent_name": agent_name,
            "mode": mode,
            "workdir": workdir,
            "request_preview": preview_text(request_text),
            "started_at": now_iso(),
            "updated_at": now_iso(),
            "pid": pid,
            "process": process,
        }
        AGENT_ACTIVITY[agent_name]["launches"] += 1
        rebuild_agent_state(agent_name)
    return run_id


def finish_agent_run(run_id: str, ok: bool, message: str, result_preview: str = "", returncode: int | None = None) -> None:
    with ACTIVITY_LOCK:
        run = ACTIVE_RUNS.pop(run_id, None)
        if not run:
            return
        agent_name = run["agent_name"]
        state = AGENT_ACTIVITY[agent_name]
        state["last_completed_at"] = now_iso()
        state["updated_at"] = now_iso()
        state["last_message"] = message
        state["last_result_preview"] = preview_text(result_preview)
        state["last_returncode"] = returncode
        state["last_run_mode"] = run["mode"]
        state["status"] = "idle" if ok else "error"
        state["status_label"] = "Parado" if ok else "Erro"
        rebuild_agent_state(agent_name)


def refresh_process_states() -> None:
    to_finish: list[tuple[str, bool, str, str, int | None]] = []
    with ACTIVITY_LOCK:
        tracked_runs = list(ACTIVE_RUNS.values())

    for run in tracked_runs:
        process = run.get("process")
        if process is None:
            continue
        returncode = process.poll()
        if returncode is None:
            continue
        ok = True
        message = "Sessao no terminal encerrada."
        if returncode not in (0, None):
            message = f"Sessao no terminal encerrada. Codigo final: {returncode}."
        to_finish.append((run["run_id"], ok, message, "", returncode))

    for run_id, ok, message, result_preview, returncode in to_finish:
        finish_agent_run(run_id, ok, message, result_preview=result_preview, returncode=returncode)


def get_activity_snapshot() -> dict:
    refresh_process_states()
    with ACTIVITY_LOCK:
        agents = [dict(value) for value in AGENT_ACTIVITY.values()]

    def sort_key(item: dict) -> tuple:
        priority = {"working": 0, "error": 1, "idle": 2}.get(item["status"], 3)
        updated = item["updated_at"] or ""
        return (priority, updated == "", updated, item["name"])

    agents.sort(key=sort_key)
    summary = {
        "working": sum(1 for agent in agents if agent["status"] == "working"),
        "idle": sum(1 for agent in agents if agent["status"] == "idle"),
        "error": sum(1 for agent in agents if agent["status"] == "error"),
        "used": sum(1 for agent in agents if agent["launches"] > 0),
        "total": len(agents),
    }
    return {"summary": summary, "agents": agents}


def decode_output(data: bytes | str | None) -> str:
    if data is None:
        return ""
    if isinstance(data, str):
        return data
    for encoding in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def run_command(command: list[str], cwd: Path | None = None, timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(
        command,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        timeout=timeout,
        shell=False,
    )


def get_guide_path() -> Path:
    for candidate in GUIDE_CANDIDATES:
        if candidate.exists():
            return candidate
    return GUIDE_CANDIDATES[-1]


def resolve_backend_executable(backend: dict) -> str | None:
    env_path = os.environ.get(backend["env_var"], "").strip()
    if env_path:
        env_candidate = Path(env_path).expanduser()
        if env_candidate.exists():
            return str(env_candidate.resolve())

    for candidate in backend["candidates"]:
        found = shutil.which(candidate)
        if found:
            return found
    return None


def detect_active_backend() -> dict:
    forced_backend = os.environ.get("AGENCY_AGENT_CLI", "").strip().lower()
    ordered_backends = CLI_BACKENDS
    if forced_backend:
        ordered_backends = sorted(CLI_BACKENDS, key=lambda item: 0 if item["id"] == forced_backend else 1)

    for backend in ordered_backends:
        executable = resolve_backend_executable(backend)
        if executable:
            return {
                "id": backend["id"],
                "label": backend["label"],
                "executable": executable,
            }

    return {
        "id": "",
        "label": "",
        "executable": "",
    }


def get_backend_login_status(active_backend: dict) -> tuple[bool, str]:
    if not active_backend.get("executable"):
        return False, "Nenhum CLI de assistente encontrado (Codex/Claude)."

    executable = active_backend["executable"]
    backend_id = active_backend["id"]

    if backend_id == "codex":
        login_result = run_command([executable, "login", "status"], timeout=30)
        login_output = "\n".join(
            part for part in [decode_output(login_result.stdout), decode_output(login_result.stderr)] if part
        ).strip()
        return login_result.returncode == 0 and "logged in" in login_output.lower(), login_output

    if backend_id == "claude":
        login_result = run_command([executable, "-p", "Respond only with OK"], timeout=45)
        login_output = "\n".join(
            part for part in [decode_output(login_result.stdout), decode_output(login_result.stderr)] if part
        ).strip()
        return login_result.returncode == 0 and "OK" in login_output, login_output

    return False, "Backend nao suportado."


def resolve_openclaw_cli() -> str | None:
    for candidate in OPENCLAW_CLI_CANDIDATES:
        if isinstance(candidate, Path):
            if candidate.exists():
                return str(candidate)
            continue
        found = shutil.which(candidate)
        if found:
            return found
    return None


def parse_json_loose(raw_text: str):
    clean = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", raw_text or "").strip()
    if not clean:
        return None

    for token in ("{", "["):
        idx = clean.find(token)
        if idx >= 0:
            candidate = clean[idx:]
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                continue

    try:
        return json.loads(clean)
    except json.JSONDecodeError:
        return None


def run_openclaw_json(args: list[str], timeout: int = 60):
    cli = resolve_openclaw_cli()
    if not cli:
        return None
    result = run_command([cli, *args], timeout=timeout)
    output = "\n".join(
        part for part in [decode_output(result.stdout), decode_output(result.stderr)] if part
    )
    if result.returncode != 0:
        return None
    return parse_json_loose(output)


def get_openclaw_activity_snapshot(active_minutes: int = 30, working_window_ms: int = 180000) -> dict:
    agents = run_openclaw_json(["agents", "list", "--json"], timeout=90) or []
    sessions_payload = run_openclaw_json(
        ["sessions", "--all-agents", "--active", str(active_minutes), "--json"],
        timeout=90,
    ) or {}
    sessions = sessions_payload.get("sessions", []) if isinstance(sessions_payload, dict) else []
    sessions_by_agent: dict[str, list[dict]] = {}
    for session in sessions:
        agent_id = (session.get("agentId") or "").strip()
        if not agent_id:
            continue
        sessions_by_agent.setdefault(agent_id, []).append(session)

    openclaw_agents = []
    working = 0
    now_ms = int(datetime.now().timestamp() * 1000)
    for agent in agents:
        agent_id = agent.get("id") or ""
        active_sessions = sessions_by_agent.get(agent_id, [])
        latest = sorted(active_sessions, key=lambda item: item.get("updatedAt", 0), reverse=True)[0] if active_sessions else {}
        age_ms = latest.get("ageMs")
        if isinstance(age_ms, (int, float)):
            age_ms = int(age_ms)
        elif latest.get("updatedAt"):
            age_ms = max(0, now_ms - int(latest["updatedAt"]))
        else:
            age_ms = None

        is_working = bool(active_sessions) and age_ms is not None and age_ms <= working_window_ms
        if is_working:
            working += 1

        openclaw_agents.append(
            {
                "id": agent_id,
                "name": agent.get("name") or agent_id,
                "workspace": agent.get("workspace") or "",
                "isDefault": bool(agent.get("isDefault")),
                "status": "working" if is_working else "idle",
                "statusLabel": "Trabalhando" if is_working else "Parado",
                "activeSessions": len(active_sessions),
                "lastUpdatedAt": latest.get("updatedAt"),
                "ageMs": age_ms,
            }
        )

    openclaw_agents.sort(key=lambda item: (item["status"] != "working", item["name"].lower()))
    return {
        "ok": True,
        "summary": {
            "total": len(openclaw_agents),
            "working": working,
            "idle": max(0, len(openclaw_agents) - working),
            "activeMinutes": active_minutes,
            "workingWindowMs": working_window_ms,
        },
        "agents": openclaw_agents,
    }


def get_status(agents: list[dict]) -> dict:
    refresh_process_states()
    active_backend = detect_active_backend()
    assistant_installed = bool(active_backend["executable"])
    assistant_label = active_backend["label"] or "Nenhum"
    assistant_id = active_backend["id"]
    executable = active_backend["executable"]
    version = ""
    logged_in = False
    login_message = ""

    if assistant_installed:
        version_result = run_command([executable, "--version"], timeout=30)
        version = decode_output(version_result.stdout or version_result.stderr).strip()
        logged_in, login_message = get_backend_login_status(active_backend)
    else:
        login_message = "Nenhum CLI de assistente encontrado."

    agents_path = AGENTS_INSTALL_PATHS.get(assistant_id, Path.home() / ".claude" / "agents")
    guide_path = get_guide_path()

    return {
        "assistant_installed": assistant_installed,
        "assistant_backend": assistant_id,
        "assistant_label": assistant_label,
        "assistant_path": executable,
        "monitor_only": MONITOR_ONLY,
        "version": version,
        "logged_in": logged_in,
        "login_message": login_message,
        "agents_count": len(agents),
        "agents_path": str(agents_path),
        "guide_path": str(guide_path),
        "repo_path": str(REPO_ROOT),
    }


def build_prompt(agent_name: str, request_text: str) -> str:
    request_text = request_text.strip()
    return (
        f"Use the {agent_name} agent.\n\n"
        f"My request:\n{request_text}\n\n"
        "Be practical, objective, and explain the work in a way a non-technical user can follow."
    )


def powershell_escape(value: str) -> str:
    return value.replace("'", "''")


def pick_folder() -> str:
    script = r"""
Add-Type -AssemblyName System.Windows.Forms
$dialog = New-Object System.Windows.Forms.FolderBrowserDialog
$dialog.Description = 'Escolha a pasta do projeto'
$dialog.ShowNewFolderButton = $true
if ($dialog.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) {
    Write-Output $dialog.SelectedPath
}
"""
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", script],
        capture_output=True,
        text=True,
        timeout=120,
        shell=False,
    )
    return (result.stdout or "").strip()


def open_assistant_session(agent_name: str, workdir: str, prompt: str, request_text: str) -> dict:
    workdir_path = Path(workdir).expanduser().resolve()
    if not workdir_path.exists():
        raise FileNotFoundError(f"Pasta nao encontrada: {workdir_path}")

    active_backend = detect_active_backend()
    if not active_backend.get("executable"):
        raise FileNotFoundError("Nenhum CLI de assistente encontrado (Codex/Claude).")

    executable = active_backend["executable"]
    copy_to_clipboard(prompt)
    command = [
        "powershell",
        "-NoExit",
        "-Command",
        f"Set-Location -LiteralPath '{powershell_escape(str(workdir_path))}'; & '{powershell_escape(executable)}'",
    ]
    creationflags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
    process = subprocess.Popen(
        command,
        cwd=str(workdir_path),
        creationflags=creationflags,
        shell=False,
    )
    run_id = start_agent_run(agent_name, "terminal_session", str(workdir_path), request_text, pid=process.pid, process=process)
    return {"run_id": run_id, "pid": process.pid}


def run_quick_query(agent_name: str, workdir: str, prompt: str, request_text: str) -> dict:
    workdir_path = Path(workdir).expanduser().resolve()
    if not workdir_path.exists():
        raise FileNotFoundError(f"Pasta nao encontrada: {workdir_path}")

    active_backend = detect_active_backend()
    if not active_backend.get("executable"):
        raise FileNotFoundError("Nenhum CLI de assistente encontrado (Codex/Claude).")

    executable = active_backend["executable"]
    backend_id = active_backend["id"]

    run_id = start_agent_run(agent_name, "quick_query", str(workdir_path), request_text)
    if backend_id == "codex":
        output_file = Path(tempfile.gettempdir()) / f"agency-codex-last-{uuid.uuid4().hex}.txt"
        result = run_command(
            [
                executable,
                "exec",
                prompt,
                "--skip-git-repo-check",
                "--output-last-message",
                str(output_file),
            ],
            cwd=workdir_path,
            timeout=900,
        )
        last_message = ""
        if output_file.exists():
            last_message = output_file.read_text(encoding="utf-8", errors="replace").strip()
            output_file.unlink(missing_ok=True)
        combined_output = last_message or "\n".join(
            part for part in [decode_output(result.stdout), decode_output(result.stderr)] if part
        ).strip()
    else:
        result = run_command([executable, "-p", prompt], cwd=workdir_path, timeout=600)
        combined_output = "\n".join(
            part for part in [decode_output(result.stdout), decode_output(result.stderr)] if part
        ).strip()

    ok = result.returncode == 0
    message = "Consulta rapida concluida." if ok else "Consulta rapida finalizada com erro."
    finish_agent_run(run_id, ok, message, result_preview=combined_output, returncode=result.returncode)
    return {"ok": ok, "output": combined_output, "returncode": result.returncode}

class DashboardHandler(BaseHTTPRequestHandler):
    agents = build_agent_catalog()
    collections = load_collections()

    def _is_port_open(self, ip: str, port: int) -> bool:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1.0)
                return s.connect_ex((ip, port)) == 0
        except Exception:
            return False

    def _send_json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_file(self, file_path: Path, content_type: str) -> None:
        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length) if length else b"{}"
        return json.loads(raw_body.decode("utf-8"))

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in ["/", "/index.html"]:
            return self._send_file(BASE_DIR / "index.html", "text/html; charset=utf-8")
        if path == "/app.js":
            return self._send_file(BASE_DIR / "app.js", "application/javascript; charset=utf-8")
        if path == "/styles.css":
            return self._send_file(BASE_DIR / "styles.css", "text/css; charset=utf-8")
        if path == "/api/agents":
            return self._send_json({"agents": self.agents, "divisions": DIVISION_META})
        if path == "/api/collections":
            return self._send_json({"collections": self.collections})
        if path == "/api/status":
            return self._send_json(get_status(self.agents))
        if path == "/api/activity":
            return self._send_json(get_activity_snapshot())
        if path == "/api/openclaw-activity":
            return self._send_json(get_openclaw_activity_snapshot())
        if path == "/api/check-ports":
            results = {
                "18789": self._is_port_open("127.0.0.1", 18789),
                "3000": self._is_port_open("127.0.0.1", 3000),
            }
            return self._send_json(results)
        if path == "/api/guide":
            guide_path = get_guide_path()
            if guide_path.exists():
                return self._send_json({"ok": True, "path": str(guide_path)})
            return self._send_json({"ok": False, "message": "Guia nao encontrado."}, status=HTTPStatus.NOT_FOUND)
        self.send_error(HTTPStatus.NOT_FOUND, "Rota nao encontrada.")

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            payload = self._read_json()
            if path == "/api/pick-folder":
                folder = pick_folder()
                if not folder:
                    return self._send_json({"ok": False, "message": "Nenhuma pasta selecionada."})
                return self._send_json({"ok": True, "folder": folder})

            if MONITOR_ONLY:
                return self._send_json(
                    {
                        "ok": False,
                        "message": "Painel em modo somente visualizacao: execucao desativada.",
                    },
                    status=HTTPStatus.FORBIDDEN,
                )

            agent_name = (payload.get("agent_name") or "").strip()
            request_text = (payload.get("request_text") or "").strip()
            workdir = (payload.get("workdir") or "").strip()

            if not agent_name or not request_text:
                return self._send_json(
                    {"ok": False, "message": "Escolha um agente e escreva a solicitacao."},
                    status=HTTPStatus.BAD_REQUEST,
                )

            if not workdir:
                workdir = str(REPO_ROOT)

            prompt = build_prompt(agent_name, request_text)

            if path == "/api/copy-prompt":
                copy_to_clipboard(prompt)
                return self._send_json({"ok": True, "message": "Prompt copiado para a area de transferencia.", "prompt": prompt})

            if path == "/api/open-session":
                backend = detect_active_backend()
                backend_label = backend.get("label") or "assistente"
                session_info = open_assistant_session(agent_name, workdir, prompt, request_text)
                return self._send_json(
                    {
                        "ok": True,
                        "message": f"Nova sessao do {backend_label} aberta no terminal. O prompt foi copiado para a area de transferencia.",
                        "prompt": prompt,
                        "session": session_info,
                    }
                )

            if path == "/api/quick-query":
                result = run_quick_query(agent_name, workdir, prompt, request_text)
                return self._send_json(result)

            return self._send_json({"ok": False, "message": "Rota invalida."}, status=HTTPStatus.NOT_FOUND)
        except subprocess.TimeoutExpired:
            return self._send_json({"ok": False, "message": "A operacao excedeu o tempo limite."}, status=HTTPStatus.REQUEST_TIMEOUT)
        except FileNotFoundError as exc:
            return self._send_json({"ok": False, "message": str(exc)}, status=HTTPStatus.BAD_REQUEST)
        except subprocess.CalledProcessError as exc:
            stderr = (exc.stderr or "").strip()
            return self._send_json({"ok": False, "message": stderr or "Falha ao executar o comando."}, status=HTTPStatus.INTERNAL_SERVER_ERROR)
        except Exception as exc:
            return self._send_json({"ok": False, "message": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)


def main() -> int:
    parser = argparse.ArgumentParser(description="Painel visual local para a Agency com Codex/Claude.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--open-browser", action="store_true")
    args = parser.parse_args()

    initialize_agent_activity(DashboardHandler.agents)
    server = ThreadingHTTPServer((args.host, args.port), DashboardHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"Painel da Agency rodando em {url}")

    if args.open_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
