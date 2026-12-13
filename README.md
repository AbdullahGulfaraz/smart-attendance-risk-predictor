# Smart Attendance Risk Predictor

A web app that tells university students where their attendance stands, how many classes they can
still miss, and (using **Logistic Regression**) how each course is likely to end.

React + Flask + MySQL (XAMPP) + scikit-learn. Complex Computing Activity, Artificial Intelligence,
BSCS-F24B (VB), Air University Kamra Campus. Instructor: Mustajab Hussain.

**Team:** `<Member 1 name, registration no.>`, `<Member 2 name, registration no.>`

![Dashboard](docs/screenshots/03_dashboard.png)

## Run it on Windows (XAMPP)

You need [XAMPP](https://www.apachefriends.org/) and [Python 3.10+](https://www.python.org/downloads/)
(tick **Add Python to PATH** while installing). Node.js is *not* needed just to run the app.

1. **Start the database:** open the XAMPP Control Panel and click **Start** for **Apache** and **MySQL**.
2. **Import the schema:** open <http://localhost/phpmyadmin>, click **Import**, choose
   `database/schema.sql`, click **Import** / **Go**. A database `smart_attendance` appears.
3. **Install:** double-click `setup.bat` (once, needs internet).
4. **Start:** double-click `run.bat`, then use <http://localhost:5000>. Keep the black window open.

Optional sample data (login `demo@student.edu` / `Demo@1234`):

```bat
cd backend
venv\Scripts\python seed_demo.py
```

### The same steps by hand (Command Prompt)

```bat
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python make_env.py
python -m ml.train_model
python run.py
```

macOS / Linux: use `python3` and `source venv/bin/activate`.

### Frontend development mode (only if you edit the React code)

Needs [Node.js 20+](https://nodejs.org/). Keep the backend running, then in a second terminal:

```bat
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. After changes run `npm run build` so `run.bat` serves the new version.

## Configuration

`backend/.env` holds the database settings. XAMPP defaults (`root`, empty password, port 3306) work
as they are. If your MySQL has a password, set `DB_PASSWORD`.

## How to use

1. Register, then **Semesters > New semester** (dates and examination weeks).
2. Add holidays and breaks.
3. **Add course** with code, credit hours, required % and class days.
4. Open the course and enter **classes held** and **absences**.
5. Read the calculated position and the AI forecast. Try the **What if?** sliders.

### Example

| Input | Output |
|---|---|
| 32 expected classes, 20 held, 2 absences, 75% required | 90% attendance, can miss 6 more |
| 32 expected, 28 held, 12 absences | 75% out of reach, best finish 62.5% |

## The AI model

* **Algorithm:** multinomial Logistic Regression (`StandardScaler` + `LogisticRegression`).
* **Data:** 5,000 simulated student-course records (`backend/ml/data/attendance_dataset.csv`).
  Inputs describe a moment mid-semester; the label comes from how the semester **ended**.
* **Result on 1,000 unseen records:** At Risk recall 87.0% (current-percentage rule: 78.1%),
  accuracy 75.3% (rule: 76.7%). We traded some accuracy for more complete warnings.
* **Limits:** data is simulated, and "Be Careful" is the hardest class (recall 29%).

```bat
python -m ml.generate_dataset            REM rebuild the CSV
python -m ml.train_model                 REM retrain, writes metrics and plots to ml\outputs
```

## Tests

```bat
cd backend
venv\Scripts\python -m unittest -v
```

20 tests. The API tests need MySQL running; they create temporary accounts and delete them.

## Troubleshooting

| Problem | Fix |
|---|---|
| "Database problem..." message | Start MySQL in XAMPP and import `schema.sql`. Check `backend/.env`. |
| MySQL will not start in XAMPP | Another MySQL is using port 3306. Stop it (Windows Services). |
| `python` is not recognised | Reinstall Python with **Add Python to PATH**. |
| Port 5000 is busy | Set `PORT=5001` in `backend/.env` and open that port. |

## Project layout

```
backend/   Flask API (app/), machine learning (ml/), tests/, seed_demo.py
frontend/  React source (src/) and built app (dist/)
database/  schema.sql
docs/      report, slides, workflow diagram, screenshots, deployment guide
```

## Put it on GitHub

Create an empty repository on github.com, then in the project folder:

```bat
git init
git add .
git commit -m "Smart Attendance Risk Predictor"
git branch -M main
git remote add origin https://github.com/<your-username>/<repository>.git
git push -u origin main
```

`.env` and `venv` are ignored, so no passwords are uploaded.

**Report:** `docs/report/` · **Slides:** `docs/slides/` · **Live demo:** `<link, if deployed>`
