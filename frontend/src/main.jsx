import { useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

async function api(path, body) {
  const r = await fetch('/api/' + path, body && {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
  if (!r.ok) throw new Error('Request failed. Check that the backend is running.')
  return r.json()
}

function App() {
  const [student, setStudent] = useState('')
  const [topic, setTopic] = useState('Python')
  const [question, setQuestion] = useState('')
  const [chat, setChat] = useState([])
  const [quiz, setQuiz] = useState(null)
  const [result, setResult] = useState('')
  const [progress, setProgress] = useState([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const ready = student.trim() && topic.trim() && !busy

  async function run(fn) {
    setBusy(true); setError('')
    try { await fn() } catch (e) { setError(e.message) }
    setBusy(false)
  }
  const ask = () => run(async () => {
    const { reply } = await api('chat', { student, topic, question })
    setChat(c => [...c, { question, reply }]); setQuestion('')
  })
  const newQuiz = () => run(async () => {
    setResult(''); setQuiz(await api('quiz', { student, topic }))
  })
  const choose = i => run(async () => {
    const r = await api('answer', { quiz_id: quiz.quiz_id, choice: i })
    setResult(r.correct ? 'Correct.' : 'Not quite. The answer is: ' + quiz.options[r.answer])
    setProgress(await api('progress/' + encodeURIComponent(student)))
  })

  return (
    <main>
      <h1>Your tutor</h1>
      <div className="row">
        <input aria-label="Name" placeholder="Your name" value={student} onChange={e => setStudent(e.target.value)} />
        <input aria-label="Topic" placeholder="Topic" value={topic} onChange={e => setTopic(e.target.value)} />
      </div>
      {error && <p role="alert">{error}</p>}

      <section>
        <h2>Ask</h2>
        {chat.map((m, i) => <div key={i}><p className="me">{m.question}</p><p className="reply">{m.reply}</p></div>)}
        <div className="row">
          <input aria-label="Question" placeholder="What do you want to understand?" value={question} onChange={e => setQuestion(e.target.value)} />
          <button disabled={!ready || !question.trim()} onClick={ask}>Ask tutor</button>
        </div>
      </section>

      <section>
        <h2>Practise</h2>
        <button disabled={!ready} onClick={newQuiz}>New question</button>
        {quiz && <>
          <p>{quiz.question}</p>
          {quiz.options.map((o, i) =>
            <button className="option" key={i} disabled={busy || !!result} onClick={() => choose(i)}>{o}</button>)}
          <p aria-live="polite">{result}</p>
        </>}
      </section>

      <section>
        <h2>Progress</h2>
        {progress.length === 0 && <p>Answer a question to see your level.</p>}
        {progress.map(p => <label key={p.topic}>{p.topic}: {p.level}<progress value={p.score} max="1" /></label>)}
      </section>
    </main>
  )
}
createRoot(document.getElementById('root')).render(<App />)
