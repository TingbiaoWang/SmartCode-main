import { useEffect, useState } from 'react';
import { Plus, RefreshCw, Save } from 'lucide-react';
import { adminApi } from '../../api/admin';

const addresses = {
  gemini: 'https://generativelanguage.googleapis.com',
  openai: 'https://api.openai.com/v1',
};

const emptyDraft = () => ({
  id: null, name: '', protocol: 'openai', base_url: addresses.openai,
  model: '', api_key: '', has_api_key: false,
});

const inputClass = 'w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-transparent';
const secondaryClass = 'inline-flex items-center justify-center gap-2 rounded-lg border border-gray-300 px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50';
const primaryClass = 'inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50';

export default function AdminAIProvidersScreen() {
  const [state, setState] = useState(null);
  const [draft, setDraft] = useState(null);
  const [models, setModels] = useState([]);
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [replaceKey, setReplaceKey] = useState(false);

  useEffect(() => {
    adminApi.aiProviders().then(setState).catch((err) => setError(err.message));
  }, []);

  function selectDraft(provider = emptyDraft()) {
    setDraft({ ...provider, api_key: '' });
    setReplaceKey(!provider.has_api_key);
    setModels([]);
    setError('');
    setMessage('');
  }

  function change(field, value) {
    setDraft((previous) => ({ ...previous, [field]: value }));
    setMessage('');
  }

  function payload() {
    return {
      id: draft.id, name: draft.name, protocol: draft.protocol,
      base_url: draft.base_url, model: draft.model,
      api_key: replaceKey ? draft.api_key : null,
    };
  }

  async function perform(action, operation) {
    setBusy(action);
    setError('');
    setMessage('');
    try {
      await operation();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy('');
    }
  }

  const environment = draft?.id === 'environment';
  const active = state?.providers.find((provider) => provider.id === state.active_id);

  return (
    <div className="max-w-7xl mx-auto p-6 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">AI Providers</h1>
          <p className="text-sm text-gray-500 mt-1">Manage the AI service used by SmartCode.</p>
        </div>
        <button className={primaryClass} disabled={!!busy || !state} onClick={() => selectDraft()}>
          <Plus className="w-4 h-4" /> Add provider
        </button>
      </div>

      {error && <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {message && <div role="status" className="rounded-lg border border-green-200 bg-green-50 p-3 text-sm text-green-700">{message}</div>}

      <section className="bg-white rounded-xl shadow-md p-6 space-y-4">
        <p className="text-sm text-gray-600">
          Active provider: <strong className="text-gray-900">{active ? `${active.name} · ${active.model || 'No model'}` : 'Loading…'}</strong>
          {active && !active.enabled && <span className="ml-2 text-amber-700">Not configured</span>}
        </p>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs uppercase text-gray-500 border-b">
              <tr><th className="py-3 pr-4">Name</th><th className="pr-4">Protocol</th><th className="pr-4">Model</th><th>Actions</th></tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {state?.providers.map((provider) => (
                <tr key={provider.id}>
                  <td className="py-3 pr-4 font-medium text-gray-800">{provider.name}</td>
                  <td className="pr-4">{provider.protocol === 'gemini' ? 'Gemini' : 'OpenAI compatible'}</td>
                  <td className="pr-4 break-all">{provider.model}</td>
                  <td className="py-2">
                    <div className="flex flex-wrap gap-2 items-center">
                      <button className={secondaryClass} disabled={!!busy} onClick={() => selectDraft(provider)}>{provider.id === 'environment' ? 'View' : 'Edit'}</button>
                      {state.active_id === provider.id ? <span className="text-green-700 font-medium">Active</span> : (
                        <button className={secondaryClass} disabled={!!busy} onClick={() => perform('activate', async () => {
                          setState(await adminApi.activateAIProvider(provider.id));
                          setMessage('Active provider updated. New AI requests will use this model.');
                        })}>Activate</button>
                      )}
                      {provider.id !== 'environment' && <button className="text-red-600 hover:underline px-2 disabled:opacity-50" disabled={!!busy} onClick={() => {
                        if (window.confirm(`Delete ${provider.name}?`)) perform('delete', async () => {
                          setState(await adminApi.deleteAIProvider(provider.id));
                          if (draft?.id === provider.id) setDraft(null);
                        });
                      }}>Delete</button>}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {draft && <section className="bg-white rounded-xl shadow-md p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">{environment ? 'Environment provider' : draft.id ? 'Edit provider' : 'New provider'}</h2>
        <form className="space-y-4" onSubmit={(event) => {
          event.preventDefault();
          perform('save', async () => {
            const updated = await adminApi.saveAIProvider(payload());
            setState(updated);
            setDraft(null);
            setMessage(draft.id === updated.active_id
              ? 'Provider saved. New AI requests will use the updated configuration.'
              : 'Provider saved. Activate it to use it for new AI requests.');
          });
        }}>
          <fieldset disabled={!!busy} className="space-y-4">
            <div className="grid sm:grid-cols-2 gap-4">
              <label className="block text-sm font-medium text-gray-700">Name
                <input className={`${inputClass} mt-1`} value={draft.name} readOnly={environment} required maxLength={100} onChange={(e) => change('name', e.target.value)} />
              </label>
              <label className="block text-sm font-medium text-gray-700">API protocol
                <select className={`${inputClass} mt-1`} value={draft.protocol} disabled={environment} onChange={(e) => {
                  const protocol = e.target.value;
                  setDraft((previous) => ({ ...previous, protocol, base_url: addresses[protocol], model: '' }));
                  setModels([]);
                  setReplaceKey(true);
                }}>
                  <option value="openai">OpenAI compatible (Chat Completions)</option>
                  <option value="gemini">Google Gemini</option>
                </select>
              </label>
            </div>
            <label className="block text-sm font-medium text-gray-700">API base URL
              <input className={`${inputClass} mt-1`} type="url" value={draft.base_url} readOnly={environment} required onChange={(e) => { change('base_url', e.target.value); setModels([]); }} />
              <span className="block font-normal text-gray-500 text-xs mt-1">{draft.protocol === 'openai' ? 'Use the API base URL, e.g. https://api.openai.com/v1.' : 'Use the Gemini API host.'}</span>
            </label>
            <div>
              <label className="block text-sm font-medium text-gray-700">API Key
                <input className={`${inputClass} mt-1`} type="password" autoComplete="new-password" value={draft.api_key} disabled={environment || !replaceKey} placeholder={draft.has_api_key && !replaceKey ? 'Saved key' : 'Enter API key'} onChange={(e) => change('api_key', e.target.value)} />
              </label>
              {!environment && draft.has_api_key && <label className="flex gap-2 items-center mt-2 text-sm text-gray-600">
                <input type="checkbox" checked={replaceKey} onChange={(e) => { setReplaceKey(e.target.checked); change('api_key', ''); }} /> Replace saved key
              </label>}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700" htmlFor="ai-provider-model">Model</label>
              <div className="flex flex-wrap gap-2 mt-1">
                <input id="ai-provider-model" className={`${inputClass} flex-1 min-w-48`} value={draft.model} required readOnly={environment} placeholder="Enter model ID or select from list" onChange={(e) => change('model', e.target.value)} />
                {!environment && <button type="button" className={secondaryClass} onClick={() => perform('models', async () => {
                  const result = await adminApi.aiModels(payload());
                  setModels(result.models);
                  setMessage(`${result.models.length} models found. Select a model or enter its ID manually.`);
                })}><RefreshCw className="w-4 h-4" /> Fetch models</button>}
              </div>
              {models.length > 0 && !environment && (
                <select aria-label="Available models" className={`${inputClass} mt-2`} value={models.includes(draft.model) ? draft.model : ''} onChange={(e) => change('model', e.target.value)}>
                  <option value="">Select an available model</option>
                  {models.map((model) => <option key={model} value={model}>{model}</option>)}
                </select>
              )}
            </div>
          </fieldset>
          <div className="flex flex-wrap gap-3 pt-2">
            <button type="button" className={secondaryClass} disabled={!!busy || !draft.model} onClick={() => perform('test', async () => {
              const result = await adminApi.testAIProvider(payload());
              setMessage(result.message);
            })}>{busy === 'test' ? 'Testing…' : 'Test connection'}</button>
            {!environment && <button type="submit" className={primaryClass} disabled={!!busy}><Save className="w-4 h-4" /> {busy === 'save' ? 'Saving…' : 'Save provider'}</button>}
            <button type="button" className={secondaryClass} disabled={!!busy} onClick={() => setDraft(null)}>Cancel</button>
          </div>
        </form>
      </section>}
    </div>
  );
}
