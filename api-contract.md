# Local Booking API — training fixture

Run an intentionally simple REST-style booking service locally. All records are fictitious, in memory, and disappear on restart. No external system is contacted. The public demo bearer token is `training-demo-token`; it is a local exercise value, not a real secret. Do not use this fixture as a production service.

| Method | Path | Auth | Expected status / behavior |
|---|---|---|---|
| GET | /health | None | 200, `{ "status": "ok" }` |
| GET | /bookings | None | 200, array in `bookings` |
| POST | /bookings | None | 201 + assigned ID, or 400 for invalid fields |
| GET | /bookings/{id} | None | 200 matching record; 404 if absent |
| PATCH | /bookings/{id} | Bearer training token | 200 when depositPaid is Boolean; 401 without auth; 400 invalid payload; 404 missing ID |
| DELETE | /bookings/{id} | Bearer training token | 204 empty body; 401 without auth; 404 missing ID |

## Booking rules
`firstName` / `lastName`: nonblank strings. `checkIn` / `checkOut`: ISO dates YYYY-MM-DD, checkout **strictly later** than checkin. `guests`: integer 1–4 inclusive. `totalPrice`: number > 0. `depositPaid`: Boolean. Successful creation echoes fields and a positive integer ID.

**Seeded defect:** the fixture intentionally omits the checkout > checkin validation. A negative date-order test should expose this. Exercise in defect reporting, not a defect in the real bookstore site.
