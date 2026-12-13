import { Alert, Loading } from '../components/ui.jsx'
import { useApi } from '../hooks.js'

const pct = (v) => `${(v * 100).toFixed(1)}%`

export default function ModelInfo() {
  const { data, error, loading } = useApi('/model-info')
  if (loading) return <Loading />
  if (error) return <Alert>{error}</Alert>
  if (!data) return <Loading />
  const labels = ['Safe', 'Be Careful', 'At Risk']

  return (
    <>
      <h1>About the AI</h1>
      <section className="card prose">
        <p>
          A Logistic Regression model, built with scikit-learn, forecasts whether each course will finish
          Safe, Be Careful or At Risk. It was trained on {data.train_rows.toLocaleString()} simulated student
          records and tested on {data.test_rows.toLocaleString()} it had never seen.
        </p>
        <p>
          It only knows classes held, absences, expected classes and the requirement. It cannot know about
          illness or future plans, so treat the forecast as an early warning.
        </p>
      </section>
      <section className="card">
        <h2>Results on unseen records</h2>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Method</th><th>Accuracy</th><th>Macro F1</th><th>At Risk caught</th></tr></thead>
            <tbody>
              {Object.entries(data.models).map(([name, m]) => (
                <tr key={name} className={name === 'LR + warning threshold' ? 'chosen' : ''}>
                  <td>{name}{name === 'LR + warning threshold' && ' (used here)'}</td>
                  <td>{pct(m.accuracy)}</td><td>{pct(m.macro_f1)}</td><td>{pct(m.at_risk_recall)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="note">
          The warning threshold gives up a little accuracy so that more students who will fall short are warned.
        </p>
      </section>
      <section className="card">
        <h2>Confusion matrix</h2>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Actual result</th>{labels.map((l) => <th key={l}>Predicted {l}</th>)}</tr></thead>
            <tbody>
              {data.confusion_matrix.map((row, i) => (
                <tr key={labels[i]}>
                  <td>{labels[i]}</td>
                  {row.map((n, j) => <td key={j} className={i === j ? 'chosen' : ''}>{n}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </>
  )
}
