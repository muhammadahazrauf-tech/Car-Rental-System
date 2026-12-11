# DriveEasy – Car Rental Management System

A full-stack Car Rental Management System developed as a university group project using React.js, Flask, MongoDB, and Google Gemini AI.

## Project Overview

DriveEasy is a web-based car rental application that allows customers to explore available vehicles, make bookings, manage reservations, and receive AI-assisted vehicle recommendations.

The system also provides administrative features for managing vehicles, bookings, and revenue reports.

## Technologies Used

| Technology | Purpose |
|---|---|
| React.js | Frontend development |
| Vite | Frontend development server |
| Python | Backend programming |
| Flask | Backend API |
| MongoDB | Database management |
| Socket.IO | Real-time communication |
| Google Gemini AI | AI assistant |
| JWT | Authentication |

## Main Features

### Customer Features
- User registration and login.
- Browse available cars.
- Search and filter vehicles.
- Book vehicles for selected dates.
- View booking history.
- Cancel eligible bookings.
- AI-powered car recommendations.

### Admin Features
- Add, update, and delete cars.
- Manage customer bookings.
- Monitor booking statistics.
- Generate revenue reports.

### AI Assistant
The application includes a Gemini-powered AI assistant that allows customers to describe their requirements in natural language.

For example:

"I need an SUV for 6 people under 20,000."

The assistant converts the request into search filters, retrieves matching vehicles through the backend, and generates a response.

## Database Concepts Implemented

This project demonstrates practical implementation of Advanced Database Management System concepts:

- MongoDB schema validation.
- Database indexing.
- Query optimization using explain.
- Aggregation pipelines.
- Database transactions.
- Concurrency control.
- Data seeding.
- Pagination.

## Project Structure

```text
Car-Rental-System/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── contexts/
│   │   ├── hooks/
│   │   └── pages/
│   └── package.json
│
├── backend/
│   ├── config/
│   ├── controllers/
│   ├── middleware/
│   ├── routes/
│   ├── services/
│   ├── utils/
│   ├── app.py
│   └── requirements.txt
│
├── database/
│   ├── indexes/
│   ├── queries/
│   ├── schema/
│   └── seed/
│
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/muhammadahazrauf-tech/Car-Rental-System.git
cd Car-Rental-System
```

### 2. Backend Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r backend/requirements.txt
```

Create a `backend/.env` file and configure the required environment variables:

```env
MONGO_URI=your_mongodb_connection_string
GEMINI_API_KEY=your_gemini_api_key
```

### 3. Frontend Setup

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

### 4. Run the Backend

Open another terminal from the project root:

```bash
cd backend
python app.py
```

Make sure MongoDB is running and properly configured. A replica set is required for transaction support.

## Learning Outcomes

Through this project, we gained practical experience in:

- Full-stack web application development.
- Frontend and backend integration.
- REST API development.
- MongoDB database design.
- Authentication and authorization.
- Database transactions and concurrency.
- AI integration using Gemini API.
- Version control using Git and GitHub.

## Project Information

**Project Name:** DriveEasy – Car Rental Management System

**Project Type:** University Group Project

**Team Size:** 2 Members

**Supervision:** Developed under the supervision of our course instructor Muhammad Moiz Rashad.

**Repository:** [GitHub – Car Rental Management System](https://github.com/muhammadahazrauf-tech/Car-Rental-System)
