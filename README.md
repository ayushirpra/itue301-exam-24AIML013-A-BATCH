# SwiftParcel — Courier Booking & Tracking System

**Practical Exam Project | ITUE301 | 24AIML013 | A Batch**

---

## 1. Project Overview

SwiftParcel is a full-stack courier booking and tracking web application. Customers register, log in, book parcels from operational hubs, track their parcel status, and cancel booked parcels. Agents manage hub availability and advance parcel statuses. The system demonstrates JWT authentication, MongoDB persistence, in-memory caching, asynchronous event-driven notifications, and React lazy loading.

---

## 2. Technology Stack

| Layer       | Technology                           |
|-------------|--------------------------------------|
| Frontend    | React 18, Vite 5, React Router v6   |
| Backend     | Node.js, Express.js                  |
| Database    | MongoDB, Mongoose                    |
| Auth        | JWT (jsonwebtoken), bcryptjs         |
| Caching     | node-cache (TTL: 60 s)              |
| Events      | Node.js EventEmitter                 |

---

## 3. Features

- **Customer**: register, login, book parcels, view own parcels with status filters, cancel booked parcels.
- **Agent**: toggle hub operational status, advance parcel status one step forward.
- **Backend charge calculation**: `₹50 + ₹20 × kg`, express ×1.5, rounded.
- **Live charge preview** on the booking form (mirrors backend formula).
- **JWT authentication** with 1-hour expiry, role-based access.
- **Hub caching** with `X-Cache: HIT/MISS` headers and automatic invalidation on toggle.
- **Async SMS notification** via EventEmitter — API responds before the 2-second notification completes.
- **Lazy-loaded AgentPanel** — separate Vite chunk loaded only when navigating to `/agent`.

---

## 4. Folder Structure

```
24AIML013/
├── backend/
│   ├── cache/
│   │   └── hubCache.js
│   ├── events/
│   │   └── notifier.js
│   ├── middleware/
│   │   ├── authGuard.js
│   │   ├── authorize.js
│   │   ├── errorHandler.js
│   │   ├── requestLogger.js
│   │   └── validateParcel.js
│   ├── models/
│   │   ├── Customer.js
│   │   ├── Hub.js
│   │   └── Parcel.js
│   ├── routes/
│   │   ├── auth.js
│   │   ├── hubs.js
│   │   └── parcels.js
│   ├── package.json
│   ├── seed.js
│   └── server.js
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── NavBar.jsx
│   │   │   ├── ParcelCard.jsx
│   │   │   └── ProtectedRoute.jsx
│   │   ├── context/
│   │   │   └── AuthContext.jsx
│   │   ├── pages/
│   │   │   ├── AgentPanel.jsx
│   │   │   ├── BookParcel.jsx
│   │   │   ├── Login.jsx
│   │   │   └── MyParcels.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .env.example
├── .gitignore
└── README.md
```

---

## 5. Installation and Run

### Prerequisites
- Node.js ≥ 18
- MongoDB running locally on port 27017

### Backend
```bash
cd backend
npm install
# Copy .env.example to .env and fill values
cp ../.env.example .env
node seed.js       # Seed hub data
npm start          # Starts on port 5000
```

### Frontend
```bash
cd frontend
npm install
npm run dev        # Starts on http://localhost:5173
```

---

## 6. MongoDB Configuration and Seeding

The seed script (`backend/seed.js`) creates 4 hubs:

| Hub Name                | City       | Status      |
|-------------------------|------------|-------------|
| Ahmedabad Central Hub   | Ahmedabad  | Operational |
| Surat Logistics Hub     | Surat      | Operational |
| Vadodara Hub            | Vadodara   | Operational |
| Rajkot Hub (Offline)    | Rajkot     | **Inactive** |

```bash
cd backend && node seed.js
```

---

## 7. Environment Variables

Create `backend/.env` based on `.env.example`:

```env
MONGO_URI=mongodb://localhost:27017/swiftparcel
JWT_SECRET=your_jwt_secret_here
PORT=5000
```

**Never commit `.env` to Git.**

---

## 8. API Endpoint Documentation

Base URL: `http://localhost:5000/api/v1`

| Method | Endpoint                       | Auth    | Role       | Description                          |
|--------|--------------------------------|---------|------------|--------------------------------------|
| POST   | /auth/register                 | None    | —          | Register new customer                |
| POST   | /auth/login                    | None    | —          | Login, returns JWT                   |
| GET    | /hubs                          | None    | —          | List all hubs (cached, 60 s)        |
| PATCH  | /hubs/:id                      | Bearer  | agent/admin| Toggle hub isOperational             |
| POST   | /parcels                       | Bearer  | customer   | Book a new parcel                    |
| GET    | /parcels/my                    | Bearer  | customer   | List own parcels (with hub details)  |
| PATCH  | /parcels/:id/cancel            | Bearer  | customer   | Cancel a booked parcel               |
| PATCH  | /parcels/:id/status            | Bearer  | agent/admin| Advance parcel status one step       |

### Response Format
```json
{ "success": true, "data": { ... } }
{ "success": false, "message": "Error description" }
```

### HTTP Status Codes
- 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 409 Conflict, 500 Server Error

---

## 9. Authentication and Authorization

- Registration always assigns `role: customer`. Agent accounts must be created directly in MongoDB.
- Passwords are hashed with bcrypt (salt rounds: 10) and never returned in API responses (Mongoose `select: false`).
- JWT payload: `{ id, role }`, expiry: 1 hour.
- `authGuard` middleware verifies the token on every protected route.
- `authorize(...roles)` middleware checks the role in the JWT payload.
- Frontend `ProtectedRoute` redirects unauthenticated users to `/login` and blocks wrong roles.

---

## 10. Caching Implementation

**Library:** `node-cache` with TTL = 60 seconds  
**Key:** `hubs:all`  
**Header:** `X-Cache: HIT` or `X-Cache: MISS`  
**Invalidation:** any `PATCH /hubs/:id` deletes the key immediately.

### Measured Response Times

| Request # | Type | X-Cache | Response Time (ms) |
|-----------|------|---------|--------------------|
| 1         | GET /hubs | MISS | ~10 ms (DB query)   |
| 2         | GET /hubs | HIT  | ~1 ms               |
| 3         | GET /hubs | HIT  | ~1 ms               |
| 4         | PATCH /hubs/:id (toggle) | — | — (cache invalidated) |
| 5         | GET /hubs | MISS | ~2 ms (DB query)    |
| 6         | GET /hubs | HIT  | ~1 ms               |

Average MISS: ~6 ms (with cold DB) | Average HIT: ~1 ms

*(Measured via requestLogger middleware; times from server log.)*

---

## 11. EventEmitter Notification

A custom `ParcelNotifier` extends `EventEmitter`. After a parcel is saved to MongoDB:

1. `notifier.emit('parcel-booked', { trackingId, destinationCity, email })` fires immediately.
2. The API returns `201 Created` **without waiting** for the notification.
3. The listener logs `[NOTIFY] start`, waits 2 seconds with `setTimeout`, then logs `[NOTIFY] done`.

**Proof from actual server log:**
```
[NOTIFY] start 2026-12-08T08:23:35.188Z — Sending SMS for SWP1796718215186893 to testcustomer@example.com
[2026-12-08T08:23:35.189Z] POST / 201 6ms        ← API responded HERE
[NOTIFY] done  2026-12-08T08:23:37.191Z — SMS sent  ← 2 seconds later
```

The API responded at `35.189Z`; the notification completed at `37.191Z` — 2 seconds after the response.

---

## 12. Lazy Loading — Bundle Size Comparison

Vite `npm run build` output:

```
dist/assets/AgentPanel-CvaOp_fK.js    3.30 kB │ gzip:  1.40 kB   ← separate chunk
dist/assets/index-B4yhJJ2K.js       176.69 kB │ gzip: 57.54 kB   ← main bundle
```

`AgentPanel` is loaded with `React.lazy()` and `Suspense`:

```jsx
const AgentPanel = lazy(() => import('./pages/AgentPanel.jsx'));
```

Vite detects the dynamic import and splits `AgentPanel` into its own chunk. The main bundle does **not** contain AgentPanel code. The chunk loads only when a user navigates to `/agent`.

**Before lazy loading (hypothetical, all in main):** ~180 kB  
**After lazy loading:** 176.69 kB main + 3.30 kB chunk on demand

**Browser verification:** Open DevTools → Network → set throttle to Slow 3G → navigate to `/agent`. The `AgentPanel-*.js` file appears in the network requests only at that point, with a "Loading Agent Panel..." fallback shown during load.

---

## 13. Richardson Maturity Model

SwiftParcel operates at **RMM Level 2**. Resources (`/parcels`, `/hubs`) are separately addressable via URIs, and HTTP verbs (GET, POST, PATCH) carry semantic meaning — GET retrieves, POST creates, PATCH updates. Full Level 3 (HATEOAS) is not implemented as links are not embedded in responses.

---

## 14. Scaling Analysis (3 Backend Instances)

Running three instances of SwiftParcel behind a load balancer introduces two problems. `node-cache` is an in-process, in-memory store: each instance holds its own copy of `hubs:all`, so a cache invalidation on instance A does not affect instances B or C, causing stale reads. Similarly, `EventEmitter` is process-local — a parcel booked on instance B emits only to that process's listener; there is no cross-instance notification. To scale correctly: replace `node-cache` with **Redis** (a shared external cache all instances query), and replace the EventEmitter with a **message broker such as RabbitMQ or Redis Pub/Sub** so any instance can publish a `parcel-booked` event and a dedicated worker consumes it. The Express API layer itself is stateless (JWT carries all session state), so it scales horizontally without modification once the cache and event bus are externalized.

---

## 15. Test Credentials

| Role     | Email                        | Password  |
|----------|------------------------------|-----------|
| Customer | testcustomer@example.com     | Test1234  |
| Agent    | agent@swiftparcel.com        | Agent1234 |

*(These are for local development only. Do not use in production.)*
