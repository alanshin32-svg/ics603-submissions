(() => {
  const $ = (selector) => document.querySelector(selector);
  const model = $('#model'), reasoning = $('#reasoning'), temperature = $('#temperature');
  const tempWrap = $('#temp-wrap'), reasoningWrap = $('#reasoning-wrap');
  const output = $('#max-output'), prompt = $('#system-prompt');
  const list = $('#history-list'), conversation = $('#conversation'), welcome = $('#welcome'), content = $('.content');
  const input = $('#message-input'), fileInput = $('#file-input');
  const attachment = $('#attachment-row'), fileName = $('#file-name');
  const error = $('#file-error'), status = $('#request-status');
  const form = $('#chat-form'), send = form.querySelector('[type="submit"]');
  const newChatButton = $('#new-chat'), removeFile = $('#remove-file'), attachButton = $('#attach-btn');
  const promptToggle = $('#prompt-toggle');
  const settingsControls = [model, reasoning, temperature, output, prompt, promptToggle];
  let chats = [], active = -1, pendingFiles = [], busy = false;
  const defaults = 'Real model responses · Chats stay in this tab and clear when refreshed.';
  const configs = {
    'gpt-6-luna': { reasoning: ['none', 'low', 'medium', 'high', 'xhigh'], tempMax: 2 },
    'claude-haiku-4.5': { reasoning: [], tempMax: 1 },
    'gemini-3.5-flash-lite': { reasoning: ['minimal', 'medium', 'high'], tempMax: null },
  };
  const modelNames = { 'gpt-6-luna': 'GPT-6 Luna', 'claude-haiku-4.5': 'Claude Haiku 4.5', 'gemini-3.5-flash-lite': 'Gemini 3.5 Flash-Lite' };
  const fileLimits = { maxFilesPerChat: 2, maxTextBytes: 256 * 1024, maxPdfBytes: 5 * 1024 * 1024, maxTotalBytes: 8 * 1024 * 1024 };

  function setError(message = '') {
    error.textContent = message;
    error.classList.toggle('hidden', !message);
  }
  function lockControls(locked) {
    busy = locked;
    [...settingsControls, newChatButton, removeFile, attachButton, send, input, fileInput].forEach((control) => { control.disabled = locked; });
    send.textContent = locked ? '…' : '↑';
    send.title = locked ? 'Waiting for the model' : 'Send message';
    list.querySelectorAll('.chat-link').forEach((button) => { button.disabled = locked; });
    if (!locked) updateControls(false);
  }
  function updateControls(resetModel = false) {
    const id = model.value, config = configs[id];
    reasoning.replaceChildren(...config.reasoning.map((value) => new Option(value, value)));
    reasoningWrap.classList.toggle('hidden', id === 'claude-haiku-4.5');
    if (id !== 'claude-haiku-4.5' && (resetModel || !config.reasoning.includes(reasoning.value))) reasoning.value = 'medium';
    const showTemperature = config.tempMax !== null && (id === 'claude-haiku-4.5' || reasoning.value === 'none');
    tempWrap.classList.toggle('hidden', !showTemperature);
    temperature.min = '0'; temperature.max = String(config.tempMax ?? 2); temperature.step = '0.1';
    if (!showTemperature || resetModel) temperature.value = '';
    temperature.disabled = busy || !showTemperature;
    reasoning.disabled = busy || id === 'claude-haiku-4.5';
    output.min = '1'; output.max = '64000'; output.step = '1'; output.disabled = busy;
    if (!output.value || Number(output.value) > 64000) output.value = '1024';
  }
  function renderList() {
    list.replaceChildren();
    if (!chats.length) {
      const empty = document.createElement('div'); empty.className = 'history-empty';
      empty.textContent = 'Your recent chats will appear here.'; list.append(empty); return;
    }
    chats.forEach((chat, index) => {
      const button = document.createElement('button');
      button.className = `chat-link${index === active ? ' active' : ''}`;
      button.textContent = chat.title; button.disabled = busy;
      button.onclick = () => { if (!busy) openChat(index); };
      list.append(button);
    });
  }
  function addMessage(message) {
    const row = document.createElement('div'); row.className = `message ${message.role}`;
    if (message.role === 'assistant') {
      const avatar = document.createElement('div'); avatar.className = 'avatar'; avatar.textContent = '✦'; row.append(avatar);
    }
    const bubble = document.createElement('div'); bubble.className = 'bubble';
    if (message.role === 'assistant' && message.html) bubble.innerHTML = message.html;
    else bubble.textContent = message.text;
    (message.attachments || []).forEach((file) => {
      const chip = document.createElement('div'); chip.className = 'file-chip'; chip.textContent = `📎 ${file.filename}`; bubble.append(chip);
    });
    if (message.role === 'assistant' && (message.metadata || message.usage)) {
      const info = document.createElement('details'); info.className = 'message-info';
      const summary = document.createElement('summary'); summary.textContent = 'See message information'; info.append(summary);
      if (message.metadata) {
        const meta = document.createElement('div'); meta.className = 'message-meta'; meta.textContent = message.metadata; info.append(meta);
      }
      if (message.usage) {
      const usage = document.createElement('div'); usage.className = 'message-meta usage-details';
      const tokenLine = document.createElement('div');
      tokenLine.textContent = `Usage: ${Number(message.usage.input_tokens).toLocaleString()} input · ${Number(message.usage.output_tokens).toLocaleString()} output tokens`;
      const costLine = document.createElement('div');
      costLine.textContent = `Estimated cost: ${formatEstimatedCost(message.usage.estimated_cost_usd)}`;
      const ratesLine = document.createElement('div');
      const inputRate = formatRate(message.usage.input_price_per_million_tokens);
      const outputRate = formatRate(message.usage.output_price_per_million_tokens);
      ratesLine.append(document.createTextNode(`Rates: $${inputRate} input / $${outputRate} output per 1M tokens · `));
      const source = document.createElement('a'); source.href = message.usage.pricing_source_url;
      source.textContent = 'official pricing'; source.target = '_blank'; source.rel = 'noopener noreferrer';
      ratesLine.append(source);
      const caveat = document.createElement('div');
      caveat.textContent = `Public standard rates checked ${message.usage.pricing_as_of}; cache discounts and Gateway charges may differ.`;
      usage.append(tokenLine, costLine, ratesLine, caveat); info.append(usage);
      }
      bubble.append(info);
    }
    row.append(bubble); conversation.append(row); conversation.scrollTop = conversation.scrollHeight;
  }
  function scrollToBottom() {
    requestAnimationFrame(() => content.scrollTo({ top: content.scrollHeight, behavior: 'smooth' }));
  }
  function storedAttachmentStats() {
    const messages = active >= 0 ? chats[active].messages : [];
    const attachments = messages.flatMap((message) => message.attachments || []);
    const bytes = attachments.reduce((total, file) => {
      const encoded = file.data || '';
      const padding = encoded.endsWith('==') ? 2 : encoded.endsWith('=') ? 1 : 0;
      return total + Math.max(0, Math.floor(encoded.length * 3 / 4) - padding);
    }, 0);
    return { count: attachments.length, bytes };
  }
  function showPendingFiles() {
    fileName.textContent = pendingFiles.map((file) => file.name).join(', ');
    attachment.classList.toggle('show', pendingFiles.length > 0);
  }
  function encodeFile(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const result = String(reader.result || ''), comma = result.indexOf(',');
        if (comma < 0) return reject(new Error(`Could not read ${file.name}. Please remove it and attach it again.`));
        resolve({ filename: file.name, media_type: /\.pdf$/i.test(file.name) ? 'application/pdf' : 'text/plain', data: result.slice(comma + 1) });
      };
      reader.onerror = () => reject(new Error(`Could not read ${file.name}. Please remove it and attach it again.`));
      reader.readAsDataURL(file);
    });
  }
  function renderChat() {
    conversation.replaceChildren();
    const messages = active >= 0 ? chats[active].messages : [];
    welcome.classList.toggle('hidden', messages.length > 0);
    messages.forEach(addMessage); renderList();
    if (messages.length) scrollToBottom();
  }
  function openChat(index) {
    if (busy) return;
    active = index; pendingFiles = []; input.value = ''; fileInput.value = '';
    attachment.classList.remove('show'); setError(); status.textContent = defaults; renderChat();
  }
  function newChat() {
    if (busy) return;
    active = -1; pendingFiles = []; input.value = ''; fileInput.value = '';
    attachment.classList.remove('show'); setError(); status.textContent = defaults;
    conversation.replaceChildren(); welcome.classList.remove('hidden'); renderList();
  }
  function requestSettings() {
    const result = { max_output_tokens: Number(output.value) };
    if (model.value === 'gpt-6-luna') {
      result.reasoning_effort = reasoning.value;
      if (reasoning.value === 'none' && temperature.value !== '') result.temperature = Number(temperature.value);
    } else if (model.value === 'claude-haiku-4.5') {
      if (temperature.value !== '') result.temperature = Number(temperature.value);
    } else result.reasoning_effort = reasoning.value;
    return result;
  }
  function settingsMetadata(modelId, settings) {
    const effort = settings.reasoning_effort || 'not applicable';
    const details = [
      `Model: ${modelNames[modelId]}`,
      `Reasoning effort: ${effort}`,
      `Maximum output tokens: ${settings.max_output_tokens.toLocaleString()}`,
    ];
    if (settings.temperature !== undefined) details.push(`Temperature: ${settings.temperature}`);
    return details.join(' · ');
  }
  function formatRate(value) {
    return Number(value).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 3 });
  }
  function formatEstimatedCost(value) {
    const amount = Number(value);
    if (!Number.isFinite(amount) || amount < 0) return 'unavailable';
    if (amount > 0 && amount < 0.000001) return '<$0.000001';
    return `$${amount.toFixed(6)}`;
  }
  function errorMessage(data, fallback) {
    if (Array.isArray(data?.detail)) return data.detail.map((entry) => {
      const location = Array.isArray(entry.loc) ? entry.loc.filter((part) => part !== 'body').join('.') : '';
      return location ? `${location}: ${entry.msg}` : entry.msg;
    }).join(' ');
    return data?.detail || fallback;
  }

  model.addEventListener('change', () => updateControls(true));
  reasoning.addEventListener('change', () => updateControls(false));
  temperature.addEventListener('change', () => {
    if (!temperature.value) return;
    const max = configs[model.value].tempMax, value = Number(temperature.value);
    temperature.value = String(Math.min(max, Math.max(0, Math.round(value * 10) / 10)));
  });
  output.addEventListener('change', () => {
    if (!output.value) return;
    output.value = String(Math.min(64000, Math.max(1, Math.floor(Number(output.value) || 1))));
  });
  input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      event.stopPropagation();
      if (!send.disabled) form.requestSubmit(send);
    }
  });
  newChatButton.onclick = newChat;
  promptToggle.onclick = () => {
    prompt.classList.toggle('open'); const isOpen = prompt.classList.contains('open');
    $('#prompt-toggle-label').textContent = isOpen ? 'Hide study instructions' : 'Edit study instructions';
    $('#prompt-caret').textContent = isOpen ? '▴' : '▾';
    promptToggle.setAttribute('aria-expanded', String(isOpen));
  };
  attachButton.onclick = () => fileInput.click();
  fileInput.onchange = () => {
    const selected = Array.from(fileInput.files || []), next = [...pendingFiles, ...selected];
    const stored = storedAttachmentStats();
    const totalBytes = stored.bytes + next.reduce((sum, file) => sum + file.size, 0);
    const invalidType = selected.find((file) => !/\.(txt|pdf)$/i.test(file.name));
    const emptyFile = selected.find((file) => file.size === 0);
    const oversized = selected.find((file) => /\.pdf$/i.test(file.name) ? file.size > fileLimits.maxPdfBytes : file.size > fileLimits.maxTextBytes);
    if (invalidType) setError(`${invalidType.name} is not supported. Attach a .txt or .pdf file.`);
    else if (emptyFile) setError(`${emptyFile.name} is empty. Choose a file with content.`);
    else if (oversized) setError(`${oversized.name} exceeds the ${/\.pdf$/i.test(oversized.name) ? '5 MiB PDF' : '256 KiB text'} limit.`);
    else if (stored.count + next.length > fileLimits.maxFilesPerChat) setError('A chat can contain at most 2 attachments. Start a new chat to attach more files.');
    else if (totalBytes > fileLimits.maxTotalBytes) setError('Attachments in a chat cannot exceed 8 MiB total. Start a new chat or remove a file.');
    else { pendingFiles = next; setError(); }
    fileInput.value = '';
    showPendingFiles();
  };
  removeFile.onclick = () => {
    pendingFiles = []; fileInput.value = ''; attachment.classList.remove('show'); setError();
  };
  form.onsubmit = async (event) => {
    event.preventDefault(); if (busy) return;
    const text = input.value.trim();
    if (!text) { setError('Enter a nonblank message before sending.'); return; }
    if (!output.value) output.value = '1024';
    const selectedModel = model.value, selectedSettings = requestSettings();
    setError(); status.textContent = 'Waiting for the model…'; lockControls(true);
    try {
      const previous = active >= 0 ? chats[active].messages.map((message) => ({
        role: message.role, text: message.text,
        ...(message.attachments?.length ? { attachments: message.attachments } : {}),
      })) : [];
      const attachments = await Promise.all(pendingFiles.map(encodeFile));
      const payload = {
        model: selectedModel,
        system_prompt: prompt.value,
        settings: selectedSettings,
        messages: [...previous, { role: 'user', text, attachments }],
      };
      const response = await fetch('/api/chat', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),
      });
      let data;
      try {
        data = await response.json();
      } catch {
        throw new Error('The server returned an unreadable response. Check that the app is running, then retry.');
      }
      if (!response.ok) throw new Error(errorMessage(data, 'The model request failed. Please retry.'));
      const validUsage = data && Number.isInteger(data.input_tokens) && data.input_tokens >= 0
        && Number.isInteger(data.output_tokens) && data.output_tokens >= 0
        && Number.isFinite(data.estimated_cost_usd) && data.estimated_cost_usd >= 0
        && Number.isFinite(data.input_price_per_million_tokens) && data.input_price_per_million_tokens >= 0
        && Number.isFinite(data.output_price_per_million_tokens) && data.output_price_per_million_tokens >= 0
        && typeof data.pricing_source_url === 'string' && typeof data.pricing_as_of === 'string';
      if (!data || data.model !== selectedModel || typeof data.reply !== 'string' || !data.reply.trim()
          || typeof data.reply_html !== 'string' || !validUsage) {
        throw new Error('The server returned an incomplete response. Your draft is preserved; check the app and retry.');
      }
      const pair = [
        { role: 'user', text, attachments },
        {
          role: 'assistant', text: data.reply, html: data.reply_html,
          metadata: settingsMetadata(selectedModel, selectedSettings),
          usage: {
            input_tokens: data.input_tokens,
            output_tokens: data.output_tokens,
            estimated_cost_usd: data.estimated_cost_usd,
            input_price_per_million_tokens: data.input_price_per_million_tokens,
            output_price_per_million_tokens: data.output_price_per_million_tokens,
            pricing_source_url: data.pricing_source_url,
            pricing_as_of: data.pricing_as_of,
          },
        },
      ];
      if (active < 0) {
        chats.unshift({ title: text.slice(0, 34) + (text.length > 34 ? '…' : ''), messages: [] }); active = 0;
      }
      chats[active].messages.push(...pair); input.value = ''; pendingFiles = []; fileInput.value = '';
      attachment.classList.remove('show'); renderChat();
      status.textContent = defaults;
    } catch (error) {
      const message = error instanceof Error && error.message ? error.message : 'The request failed. Please retry.';
      const includesDraftNote = /draft (?:is preserved|is still available)/i.test(message);
      setError(includesDraftNote ? message : `${message} Your draft is preserved so you can retry.`);
      status.textContent = 'Request failed · Draft preserved';
    } finally { lockControls(false); }
  };
  updateControls(true); renderList(); status.textContent = defaults;
})();
