import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getQuizStats } from "../services/api";

function level(percent) {
  if (percent < 50) return "low";
  if (percent < 70) return "mid";
  return "high";
}

export default function QuizProgress() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    getQuizStats()
      .then((res) => setStats(res.data))
      .catch(() => setStats({ quizzes: 0, average_percent: 0, subjects: [], recent: [] }));
  }, []);

  if (!stats) return null;

  return (
    <section className="card">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h2 style={{ margin: 0 }}>🧠 Quiz progress</h2>
        <Link className="btn btn-ghost" to="/quiz">Take a quiz</Link>
      </div>

      {stats.quizzes === 0 ? (
        <p className="muted">No quizzes yet. Take your first quiz and your progress will show here.</p>
      ) : (
        <>
          <div className="quiz-summary">
            <div>
              <span className="stat-label">Quizzes taken</span>
              <div className="stat-value">{stats.quizzes}</div>
            </div>
            <div>
              <span className="stat-label">Average score</span>
              <div className="stat-value">{stats.average_percent}%</div>
            </div>
          </div>

          <h3 className="sub">By subject (weakest first)</h3>
          {stats.subjects.map((s) => (
            <div className="prow" key={s.subject}>
              <span className="cap">{s.subject}</span>
              <div className="pbar">
                <div className={`pbar-fill ${level(s.percent)}`} style={{ width: `${s.percent}%` }} />
              </div>
              <span className="ppct">{s.percent}%</span>
              {s.percent < 70 ? (
                <Link className="plink" to={`/quiz?subject=${encodeURIComponent(s.subject)}`}>
                  Practice
                </Link>
              ) : (
                <span />
              )}
            </div>
          ))}

          <h3 className="sub">Recent quizzes</h3>
          <ul className="list">
            {stats.recent.map((r) => (
              <li className="item" key={r.id}>
                <div className="grow">
                  <strong>{r.subject}</strong>
                  <span className="muted">
                    {" · "}Grade {r.grade} · {new Date(r.created_at).toLocaleDateString()}
                  </span>
                </div>
                <strong>{r.score} / {r.total}</strong>
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}