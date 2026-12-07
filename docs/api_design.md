# REST API Design (`/api/v1`)

Interactive OpenAPI/Swagger UI is automatically served at `/docs` and ReDoc at `/redoc`.

## Module 1: Authentication & Profile (`/api/v1/auth`)
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/auth/register` | Public | Register customer (name, email, mobile, password) |
| `POST` | `/auth/login` | Public | Login via email or mobile + password -> JWT access & refresh tokens |
| `POST` | `/auth/refresh` | Public | Refresh expired access token |
| `POST` | `/auth/forgot-password` | Public | Generate password reset token |
| `POST` | `/auth/reset-password` | Public | Reset password using valid token |
| `GET` | `/auth/me` | Bearer | Get current user profile |
| `PUT` | `/auth/me` | Bearer | Update profile (name, phone, gender, preferred_hair_type) |

## Module 2: AI Face Analysis (`/api/v1/face-analysis`)
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/face-analysis/analyze` | Customer | Upload front-facing photo + `consent_given=true`; runs OpenCV/MediaPipe analysis, stores to S3 & DB, and generates recommendations |
| `GET` | `/face-analysis/history` | Customer | List user's saved face analyses |
| `GET` | `/face-analysis/{analysis_id}` | Customer | Retrieve single analysis with measurements |
| `DELETE` | `/face-analysis/{analysis_id}` | Customer | Soft-delete record and delete S3 image |

## Module 3: AI Recommendations & Hairstyle Catalogue (`/api/v1/hairstyles`, `/api/v1/recommendations`)
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/hairstyles` | Public | Filter catalogue by `category`, `hair_length`, `face_shape`, `hair_type`, `is_trending` |
| `GET` | `/hairstyles/{hairstyle_id}` | Public | Hairstyle detail view |
| `GET` | `/recommendations/{face_analysis_id}` | Customer | Ranked AI recommendations with confidence scores & explanations |
| `POST` | `/recommendations/{recommendation_id}/select` | Customer | Mark recommended hairstyle as selected |
| `GET` | `/recommendations/favorites/list` | Customer | List saved favourite hairstyles |
| `POST` | `/recommendations/favorites/{hairstyle_id}` | Customer | Save hairstyle to favourites |
| `DELETE` | `/recommendations/favorites/{hairstyle_id}` | Customer | Remove from favourites |

## Module 4: Virtual Hairstyle Preview (`/api/v1/previews`)
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/previews/generate` | Customer | Overlay selected hairstyle onto customer's uploaded face photo using MediaPipe landmarks + OpenCV |
| `GET` | `/previews` | Customer | List saved virtual previews (with original + preview URLs for before/after comparison) |
| `DELETE` | `/previews/{preview_id}` | Customer | Soft-delete preview & remove generated image from S3 |

## Module 5: Grooming Services (`/api/v1/services`)
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/services` | Public | List active services with INR prices & durations |
| `POST` | `/services/calculate-quote` | Public | Calculate line-item breakdown, total INR amount & total duration for selected `service_ids` |

## Module 6: Barbers & Availability (`/api/v1/barbers`)
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/barbers` | Public | List active barbers with experience, specializations & ratings |
| `GET` | `/barbers/{barber_id}` | Public | Barber profile + published reviews |
| `GET` | `/barbers/{barber_id}/slots` | Public | Generate conflict-free slots for `date` & `duration_minutes` |

## Module 7: Appointment Booking (`/api/v1/bookings`)
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/bookings` | Customer | Create booking (`pending` for `online` payment; `confirmed` only if `pay_later` is configured & allowed) |
| `GET` | `/bookings/my` | Customer | Customer booking history & price breakdown |
| `GET` | `/bookings/{booking_id}` | Customer | Booking detail with services snapshot & payment info |
| `PUT` | `/bookings/{booking_id}/reschedule` | Customer | Reschedule appointment while checking barber availability & overlap |
| `POST` | `/bookings/{booking_id}/cancel` | Customer | Cancel appointment (triggers refund eligibility check) |

## Module 8: Razorpay Payments & Refunds (`/api/v1/payments`)
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/payments/create-order` | Customer | Create Razorpay order for a pending booking |
| `POST` | `/payments/verify` | Customer | Verify Razorpay HMAC-SHA256 signature on backend & atomically confirm booking |
| `POST` | `/payments/failure` | Customer | Record failed payment attempt & failure code/reason |
| `POST` | `/payments/webhook` | Razorpay | Verified Razorpay webhook handler (`payment.captured`, `payment.failed`, `refund.processed`) |
| `POST` | `/payments/{payment_id}/refund` | Customer/Admin | Initiate Razorpay refund & persist refund record |
| `GET` | `/payments/receipt/{booking_id}` | Customer | Structured payment receipt JSON |

## Module 9: Reviews & Ratings (`/api/v1/reviews`)
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/reviews` | Customer | Submit rating & feedback for a `completed` booking |
| `GET` | `/reviews/my` | Customer | Customer's review history |
| `GET` | `/reviews/barber/{barber_id}` | Public | Published reviews for a barber |

## Module 10: Admin Dashboard (`/api/v1/admin`)
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/admin/reports/overview` | Admin | KPIs: revenue, bookings by status, popular services, top hairstyles, barber utilization |
| `GET` / `PATCH` | `/admin/users` | Admin | List users, toggle active status or role |
| `POST` / `PUT` / `DELETE` | `/admin/services` | Admin | Create, update pricing/availability, soft-delete services |
| `POST` / `PUT` / `DELETE` | `/admin/hairstyles` | Admin | Manage hairstyle catalogue |
| `POST` / `PUT` / `DELETE` | `/admin/barbers` & `/admin/barbers/{id}/availability` | Admin | Manage individual barbers & their shift schedules/leaves |
| `GET` / `PATCH` | `/admin/appointments` | Admin | View all appointments & update status (`in_progress`, `completed`, `no_show`) |
| `GET` | `/admin/payments` | Admin | Monitor payments & refunds |
| `GET` | `/admin/ai-recommendations` | Admin | Inspect face analysis & AI recommendation logs |
