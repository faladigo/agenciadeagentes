const state = {
  agents: [],
  filteredAgents: [],
  divisions: {},
  collections: [],
  selectedCollection: null,
  activity: { summary: null, agents: [] },
  activityByAgent: {},
  selectedDivision: 'all',
  selectedAgent: null,
  monitorOnly: false,
};

const els = {
  statusBox: document.getElementById('statusBox'),
  activitySummary: document.getElementById('activitySummary'),
  activityList: document.getElementById('activityList'),
  collectionsList: document.getElementById('collectionsList'),
  workdirInput: document.getElementById('workdirInput'),
  searchInput: document.getElementById('searchInput'),
  divisionFilters: document.getElementById('divisionFilters'),
  agentsGrid: document.getElementById('agentsGrid'),
  agentsCounter: document.getElementById('agentsCounter'),
  selectedAgentBadge: document.getElementById('selectedAgentBadge'),
  requestInput: document.getElementById('requestInput'),
  resultBox: document.getElementById('resultBox'),
  refreshStatus: document.getElementById('refreshStatus'),
  refreshActivity: document.getElementById('refreshActivity'),
  pickFolder: document.getElementById('pickFolder'),
  copyPrompt: document.getElementById('copyPrompt'),
  openSession: document.getElementById('openSession'),
  quickQuery: document.getElementById('quickQuery'),
  clearResult: document.getElementById('clearResult'),
  openGuide: document.getElementById('openGuide'),
  status3008: document.getElementById('status-3008'),
  status18789: document.getElementById('status-18789'),
  status3000: document.getElementById('status-3000'),
};

function setResult(message) {
  els.resultBox.textContent = message;
}

function saveWorkdir() {
  localStorage.setItem('agency-workdir', els.workdirInput.value.trim());
}

function loadWorkdir() {
  const stored = localStorage.getItem('agency-workdir');
  if (stored) {
    els.workdirInput.value = stored;
  }
}

function renderStatus(status) {
  const assistantLabel = status.assistant_label || 'Assistente';
  const assistantReady = status.assistant_installed ? 'instalado' : 'nao encontrado';
  state.monitorOnly = Boolean(status.monitor_only);
  const className = status.logged_in ? 'status-box ok' : 'status-box warn';
  els.statusBox.className = className;
  els.statusBox.innerHTML = `
    <div><strong>Assistente:</strong> ${assistantLabel} (${assistantReady})</div>
    <div><strong>Versao:</strong> ${status.version || 'nao detectada'}</div>
    <div><strong>Login:</strong> ${status.logged_in ? 'ok' : 'pendente'}</div>
    <div><strong>Agentes instalados:</strong> ${status.agents_count}</div>
    <div><strong>Pasta dos agentes:</strong> ${status.agents_path}</div>
    <div><strong>Modo:</strong> ${state.monitorOnly ? 'somente visualizacao' : 'interativo'}</div>
    <div><strong>Mensagem:</strong> ${status.login_message || 'pronto'}</div>
  `;
  els.openSession.textContent = `Abrir ${assistantLabel} no terminal`;
  els.quickQuery.textContent = `Consulta rapida no ${assistantLabel}`;

  const disabled = state.monitorOnly;
  [els.copyPrompt, els.openSession, els.quickQuery].forEach((button) => {
    button.disabled = disabled;
    button.title = disabled ? 'Modo somente visualizacao' : '';
  });
}

function statusClass(status) {
  if (status === 'working') return 'status-pill status-working';
  if (status === 'error') return 'status-pill status-error';
  return 'status-pill status-idle';
}

function formatDateTime(value) {
  if (!value) return 'sem registro';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString('pt-BR');
}

async function fetchStatus() {
  els.statusBox.className = 'status-box loading';
  els.statusBox.textContent = 'Atualizando status...';
  const response = await fetch('/api/status');
  const data = await response.json();
  renderStatus(data);
}

function renderActivitySummary(summary) {
  if (!summary) {
    els.activitySummary.innerHTML = '';
    return;
  }
  els.activitySummary.innerHTML = `
    <div class="summary-card"><strong>${summary.working}</strong><span>Trabalhando</span></div>
    <div class="summary-card"><strong>${summary.idle}</strong><span>Parados</span></div>
    <div class="summary-card"><strong>${summary.error}</strong><span>Com erro</span></div>
    <div class="summary-card"><strong>${summary.used}</strong><span>Ja usados</span></div>
  `;
}

function renderActivityList(agents) {
  const visible = agents.filter((agent) => agent.launches > 0 || agent.status !== 'idle').slice(0, 12);
  if (!visible.length) {
    els.activityList.innerHTML = '<div class="empty-state">Nenhuma atividade registrada ainda.</div>';
    return;
  }
  els.activityList.innerHTML = visible.map((agent) => `
    <article class="activity-card">
      <div class="agent-head">
        <div>
          <h3>${agent.name}</h3>
          <p>${agent.mode_label || 'Parado'}</p>
        </div>
        <span class="${statusClass(agent.status)}">${agent.status_label}</span>
      </div>
      <p><strong>Ultima mensagem:</strong> ${agent.last_message || 'Sem mensagem.'}</p>
      <p><strong>Pedido:</strong> ${agent.current_request_preview || agent.last_result_preview || 'Sem detalhe recente.'}</p>
      <p><strong>Atualizado:</strong> ${formatDateTime(agent.updated_at || agent.last_completed_at)}</p>
      <p><strong>Execucoes ativas:</strong> ${agent.active_count}</p>
    </article>
  `).join('');
}

async function fetchActivity() {
  const response = await fetch('/api/activity');
  const data = await response.json();
  state.activity = data;
  state.activityByAgent = Object.fromEntries(data.agents.map((agent) => [agent.name, agent]));
  renderActivitySummary(data.summary);
  renderActivityList(data.agents);
  renderAgents();
}

function renderDivisionFilters() {
  const divisionEntries = Object.entries(state.divisions);
  const buttons = [
    `<button class="filter-button ${state.selectedDivision === 'all' ? 'active' : ''}" data-division="all">Todas</button>`,
    ...divisionEntries.map(([key, value]) => {
      const count = state.agents.filter((agent) => agent.division === key).length;
      const active = state.selectedDivision === key ? 'active' : '';
      return `<button class="filter-button ${active}" data-division="${key}">${value.label}<br><small>${count} agentes</small></button>`;
    }),
  ];
  els.divisionFilters.innerHTML = buttons.join('');
  els.divisionFilters.querySelectorAll('button').forEach((button) => {
    button.addEventListener('click', () => {
      state.selectedDivision = button.dataset.division;
      filterAgents();
      renderDivisionFilters();
    });
  });
}

function renderCollections() {
  if (!state.collections.length) {
    els.collectionsList.innerHTML = '<div class="empty-state">Nenhuma colecao disponivel.</div>';
    return;
  }

  els.collectionsList.innerHTML = state.collections.map((collection) => {
    const active = state.selectedCollection?.id === collection.id ? 'active' : '';
    return `
      <button class="collection-card ${active}" data-collection="${collection.id}">
        <strong>${collection.title}</strong>
        <span>${collection.summary}</span>
      </button>
    `;
  }).join('');

  els.collectionsList.querySelectorAll('.collection-card').forEach((button) => {
    button.addEventListener('click', () => {
      const collection = state.collections.find((item) => item.id === button.dataset.collection);
      toggleCollection(collection);
    });
  });
}

function toggleCollection(collection) {
  if (state.selectedCollection?.id === collection.id) {
    state.selectedCollection = null;
    renderCollections();
    filterAgents();
    return;
  }

  state.selectedCollection = collection;
  state.selectedDivision = 'all';
  els.searchInput.value = '';
  renderCollections();
  renderDivisionFilters();
  filterAgents();
  if (collection.starter_prompt) {
    els.requestInput.value = collection.starter_prompt;
  }
}

function renderAgents() {
  els.agentsCounter.textContent = `${state.filteredAgents.length} agente(s) exibidos`;

  if (!state.filteredAgents.length) {
    els.agentsGrid.innerHTML = `<div class="empty-state">Nenhum agente encontrado com esse filtro.</div>`;
    return;
  }

  els.agentsGrid.innerHTML = state.filteredAgents.map((agent) => {
    const activity = state.activityByAgent[agent.name] || {
      status: 'idle',
      status_label: 'Parado',
      mode_label: 'Parado',
      active_count: 0,
      last_message: 'Ainda nao usado pelo painel.',
      updated_at: null,
    };
    const selected = state.selectedAgent?.name === agent.name ? 'selected' : '';
    return `
      <article class="agent-card ${selected}" data-agent="${agent.name}">
        <div class="agent-head">
          <div>
            <div class="agent-meta">${agent.division_label}</div>
            <h3>${agent.name}</h3>
          </div>
          <span class="${statusClass(activity.status)}">${activity.status_label}</span>
        </div>
        <p class="agent-description">${agent.description}</p>
        <div class="agent-tracker">
          <div><strong>Status:</strong> ${activity.mode_label || 'Parado'}</div>
          <div><strong>Andamento:</strong> ${activity.last_message || 'Sem atividade recente.'}</div>
          <div><strong>Ativos agora:</strong> ${activity.active_count || 0}</div>
          <div><strong>Atualizado:</strong> ${formatDateTime(activity.updated_at || activity.last_completed_at)}</div>
        </div>
        <div class="agent-footer">${agent.relative_path}</div>
      </article>
    `;
  }).join('');

  els.agentsGrid.querySelectorAll('.agent-card').forEach((card) => {
    card.addEventListener('click', () => {
      const agent = state.agents.find((item) => item.name === card.dataset.agent);
      selectAgent(agent);
    });
  });
}

function filterAgents() {
  const search = els.searchInput.value.trim().toLowerCase();
  state.filteredAgents = state.agents.filter((agent) => {
    const divisionMatches = state.selectedDivision === 'all' || agent.division === state.selectedDivision;
    const collectionMatches = !state.selectedCollection || state.selectedCollection.agents.includes(agent.name);
    const searchMatches = !search ||
      agent.name.toLowerCase().includes(search) ||
      agent.description.toLowerCase().includes(search) ||
      agent.division_label.toLowerCase().includes(search);
    return divisionMatches && collectionMatches && searchMatches;
  });
  renderAgents();
}

function selectAgent(agent) {
  state.selectedAgent = agent;
  els.selectedAgentBadge.textContent = agent.name;
  els.selectedAgentBadge.classList.remove('empty');
  renderAgents();
  if (!els.requestInput.value.trim()) {
    els.requestInput.value = `Quero usar o agente ${agent.name} para me ajudar nesta pasta. Seja objetivo e me explique como se eu fosse iniciante.`;
  }
}

function getPayload() {
  return {
    agent_name: state.selectedAgent?.name || '',
    request_text: els.requestInput.value.trim(),
    workdir: els.workdirInput.value.trim(),
  };
}

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  return response.json();
}

async function loadAgents() {
  const response = await fetch('/api/agents');
  const data = await response.json();
  state.agents = data.agents;
  state.divisions = data.divisions;
  state.filteredAgents = data.agents;
  renderDivisionFilters();
  renderAgents();
}

async function loadCollections() {
  const response = await fetch('/api/collections');
  const data = await response.json();
  state.collections = data.collections || [];
  renderCollections();
}

async function runQuickQuery() {
  if (state.monitorOnly) {
    return setResult('Modo somente visualizacao ativo. Execucao desativada.');
  }
  const payload = getPayload();
  if (!payload.agent_name) {
    return setResult('Escolha um agente primeiro.');
  }
  if (!payload.request_text) {
    return setResult('Escreva sua solicitacao antes de executar.');
  }
  setResult('Consultando o assistente. Aguarde...');
  const data = await postJson('/api/quick-query', payload);
  setResult(data.output || data.message || 'Sem resposta.');
}

async function openSession() {
  if (state.monitorOnly) {
    return setResult('Modo somente visualizacao ativo. Execucao desativada.');
  }
  const payload = getPayload();
  if (!payload.agent_name) {
    return setResult('Escolha um agente primeiro.');
  }
  if (!payload.request_text) {
    return setResult('Escreva sua solicitacao antes de abrir o terminal.');
  }
  setResult('Abrindo uma nova sessao no terminal...');
  const data = await postJson('/api/open-session', payload);
  setResult(data.message || 'Sessao aberta.');
}

async function copyPrompt() {
  if (state.monitorOnly) {
    return setResult('Modo somente visualizacao ativo. Execucao desativada.');
  }
  const payload = getPayload();
  if (!payload.agent_name) {
    return setResult('Escolha um agente primeiro.');
  }
  if (!payload.request_text) {
    return setResult('Escreva sua solicitacao antes de copiar.');
  }
  const data = await postJson('/api/copy-prompt', payload);
  setResult(data.message || 'Prompt copiado.');
}

async function pickFolder() {
  setResult('Abrindo seletor de pasta...');
  const data = await postJson('/api/pick-folder', {});
  if (data.ok && data.folder) {
    els.workdirInput.value = data.folder;
    saveWorkdir();
    setResult(`Pasta selecionada:\n${data.folder}`);
  } else {
    setResult(data.message || 'Nenhuma pasta foi selecionada.');
  }
}

async function openGuide() {
  const response = await fetch('/api/guide');
  const data = await response.json();
  if (!data.ok) {
    return setResult(data.message || 'Guia nao encontrado.');
  }
  window.open(`file:///${data.path.replaceAll('\\', '/')}`, '_blank');
}

async function fetchPortStatus() {
  try {
    const response = await fetch('/api/check-ports');
    const data = await response.json();
    
    updatePortUI(els.status18789, data['18789']);
    updatePortUI(els.status3000, data['3000']);
  } catch (err) {
    console.error('Falha ao verificar portas', err);
  }
}

function updatePortUI(el, isOpen) {
  if (!el) return;
  el.textContent = isOpen ? 'ONLINE' : 'OFFLINE';
  el.className = `system-status ${isOpen ? 'online' : 'offline'}`;
}

function bindEvents() {
  els.searchInput.addEventListener('input', filterAgents);
  els.workdirInput.addEventListener('change', saveWorkdir);
  els.workdirInput.addEventListener('keyup', saveWorkdir);
  els.refreshStatus.addEventListener('click', fetchStatus);
  els.refreshActivity.addEventListener('click', fetchActivity);
  els.pickFolder.addEventListener('click', pickFolder);
  els.quickQuery.addEventListener('click', runQuickQuery);
  els.openSession.addEventListener('click', openSession);
  els.copyPrompt.addEventListener('click', copyPrompt);
  els.clearResult.addEventListener('click', () => setResult('Selecione um agente para comecar.'));
  els.openGuide.addEventListener('click', openGuide);
  document.querySelectorAll('.chip').forEach((button) => {
    button.addEventListener('click', () => {
      els.requestInput.value = button.dataset.template;
    });
  });
}

async function init() {
  loadWorkdir();
  bindEvents();
  await Promise.all([loadAgents(), loadCollections(), fetchStatus(), fetchActivity(), fetchPortStatus()]);
  window.setInterval(fetchActivity, 3000);
  window.setInterval(fetchPortStatus, 5000);
}

init().catch((error) => {
  setResult(`Falha ao carregar o painel: ${error.message}`);
});
