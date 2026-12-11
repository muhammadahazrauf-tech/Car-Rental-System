# DriveEasy - Car Rental Management System

React (Vite) frontend, Python Flask backend, MongoDB, and Gemini AI integration.

```
car-rental-system/
├── frontend/   React app (pages, components, api.js)
├── backend/    app.py, config/, routes/, controllers/, middleware/, utils/, .env
└── database/   schema/validators.py, indexes/indexes.py, seed/seed.py, queries/
```

Use the full path to your Python in PowerShell (the plain `python` on this PC is sqlmap's):

```
$py = "C:\Path\To\Python\python.exe"
```

## 1. MongoDB as a replica set (needed for transactions)

Transactions do not work on a standalone MongoDB. Run a one-node replica set on port 27018
(your normal 27017 server can stay as it is). Terminal A, leave it open:

```
mkdir C:\data\rs0
& "C:\Program Files\MongoDB\Server\8.0\bin\mongod.exe" --dbpath C:\data\rs0 --port 27018 --replSet rs0
```

Change `8.0` to your version folder. Then, once only, open Compass, connect to
`mongodb://localhost:27018/?directConnection=true`, open the shell at the bottom and run:

```
rs.initiate({ _id: "rs0", members: [{ _id: 0, host: "localhost:27018" }] })
```

Then set this line in `backend/.env`:

```
MONGO_URI=mongodb://localhost:27018/?replicaSet=rs0
```

(If you skip this, the app still runs on a standalone server but prints "Transactions: OFF".)

## 2. Database scripts (run from the project root, not in the website)

```
& $py -m pip install -r backend\requirements.txt
& $py database\schema\validators.py        # 1. validation rules
& $py database\seed\seed.py                # 2. 10,000 bookings + 200 cars + 500 users
& $py database\queries\explain.py          # 3. before/after index test (screenshot it)
```

## 3. Run the app

```
cd backend
& $py app.py                               # terminal B
cd frontend
npm install
npm run dev                                # terminal C  ->  http://localhost:5173
```

Admin login: `admin@carrental.com` / `admin123`. Seeded customers: `customer0@seed.com` / `password123`.

## 4. Concurrency test (backend must be running)

```
& $py database\queries\concurrency_test.py
```

10 parallel requests for the same car and dates: exactly 1 succeeds, 9 are rejected.

## Where each lab feature lives

| Feature           | File                                                                              |
| ----------------- | --------------------------------------------------------------------------------- |
| Validation        | database/schema/validators.py                                                     |
| Indexes + explain | database/indexes/indexes.py, database/queries/explain.py                          |
| Aggregation       | backend/controllers/report_controller.py (admin Reports section)                  |
| Transaction       | backend/config/db.py (run_transaction), backend/controllers/booking_controller.py |
| Concurrency       | booking_controller.book_car + database/queries/concurrency_test.py                |
| Access control    | backend/middleware/auth.py (JWT + admin role check)                               |
| Large data        | database/seed/seed.py, pagination in car/booking controllers                      |

## AI assistant (Gemini)

A floating "Ask AI" button on the website lets a logged-in customer describe a trip in plain words
("SUV for 6 people under 20000"). Flow: Gemini turns the sentence into search filters, the backend
validates them and runs the MongoDB query itself, then Gemini writes a short reply about the real cars found.
Gemini never reads or writes the database directly.

1. Get a free key at https://aistudio.google.com/apikey
2. Paste it in `backend/.env`: `GEMINI_API_KEY=your_key_here`
3. Restart the backend.

- Without a key (or if Gemini is down or out of quota) it falls back to a simple keyword search, so the demo still works. Each reply is tagged "Gemini" or "basic search".
- `GEMINI_MODELS` lists models to try in order. Google renames and retires models often, so if you see "basic search" with a key set, check the backend log and update the names from the AI Studio model list.
- The free tier may use prompts to improve Google products, and only the customer's message and public car details are sent. No names, emails or bookings.
- Limits: login required, 15 messages per minute per user, 400 characters per message. Each chat is saved in the `ai_logs` collection.
- Code: `backend/services/gemini.py`, `backend/controllers/ai_controller.py`, `frontend/src/components/AiAssistant.jsx`.

## API

| Method          | Route                                                                 | Access         |
| --------------- | --------------------------------------------------------------------- | -------------- |
| POST            | /api/auth/register, /api/auth/login                                   | public         |
| GET             | /api/auth/me                                                          | logged in      |
| GET             | /api/cars?page=&limit=&search=&type=&available=true                   | public         |
| GET             | /api/cars/:id/booked-dates                                            | public         |
| POST/PUT/DELETE | /api/cars, /api/cars/:id                                              | admin          |
| POST            | /api/bookings                                                         | logged in      |
| GET             | /api/bookings/my                                                      | logged in      |
| GET             | /api/bookings?page=&limit=&status=                                    | admin          |
| PATCH           | /api/bookings/:id/cancel                                              | owner or admin |
| POST            | /api/ai/chat                                                          | logged in      |
| GET             | /api/stats, /api/reports/revenue-by-type, /monthly-revenue, /top-cars | admin          |

Car Rental Management System using React, Flask, MongoDB and Gemini AI.
