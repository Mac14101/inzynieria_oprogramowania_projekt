import { useState, type FormEvent } from 'react';

function App() {
  const [file, setFile] = useState<File | null>(null);
  const [faces, setFaces] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState('');

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) return;
    if (result) URL.revokeObjectURL(result);
    setResult(''); setError(''); setBusy(true);
    try {
      const form = new FormData();
      form.append('file', file);
      form.append('blur_faces', String(faces));
      const response = await fetch('/api/video/blur', { method: 'POST', body: form });
      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(typeof body?.detail === 'string' ? body.detail : 'Nie udało się przetworzyć nagrania.');
      }
      setResult(URL.createObjectURL(await response.blob()));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Błąd połączenia z backendem.');
    } finally { setBusy(false); }
  }

  return <main className="container">
    <h1>Maskowanie obrazu</h1>
    <p>Wybierz nagranie MP4 lub MOV, aby zamaskować wykryte tablice rejestracyjne.</p>
    <p className="notice">Wersja testowa. Detekcja może pomijać tablice i twarze. Dźwięk nie jest zmieniany. Przed udostępnieniem sprawdź całe nagranie.</p>
    <form onSubmit={submit}>
      <label htmlFor="video">Plik wideo</label>
      <input id="video" type="file" accept=".mp4,.mov,video/mp4,video/quicktime" required disabled={busy} onChange={event => setFile(event.target.files?.[0] ?? null)} />
      <label className="check"><input type="checkbox" checked={faces} disabled={busy} onChange={event => setFaces(event.target.checked)} /> Maskuj również twarze (eksperymentalnie)</label>
      <button disabled={busy || !file}>{busy ? 'Przetwarzanie…' : 'Przetwórz nagranie'}</button>
      {busy && <p role="status">Przetwarzanie może potrwać kilka minut. Nie zamykaj strony.</p>}
      {error && <p role="alert" className="error">{error}</p>}
    </form>
    {result && <section><h2>Wynik do sprawdzenia</h2><video controls src={result} /><p><a href={result} download="pseudonimizowane.mp4">Pobierz plik wynikowy</a></p></section>}
  </main>;
}
export default App;
