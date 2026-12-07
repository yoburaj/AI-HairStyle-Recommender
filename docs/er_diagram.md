# Database Architecture & Entity-Relationship Diagram

## 1. Complete Mermaid ER Diagram

```mermaid
erDiagram
    users ||--o{ face_analysis : "uploads photo for"
    users ||--o{ ai_recommendations : "receives"
    users ||--o{ favorite_hairstyles : "saves"
    users ||--o{ bookings : "books"
    users ||--o{ payments : "initiates"
    users ||--o{ reviews : "writes"

    face_analysis ||--o{ ai_recommendations : "generates"
    face_analysis ||--o{ favorite_hairstyles : "optionally_linked_to"
    face_analysis ||--o{ bookings : "optionally_informs"
    face_analysis ||--o{ virtual_previews : "renders"

    hairstyles ||--o{ ai_recommendations : "recommended_in"
    hairstyles ||--o{ favorite_hairstyles : "saved_as"
    hairstyles ||--o{ bookings : "selected_in"
    hairstyles ||--o{ virtual_previews : "overlaid_in"

    users ||--o{ virtual_previews : "saves"

    barbers ||--o{ barber_availability : "defines"
    barbers ||--o{ bookings : "assigned_to"
    barbers ||--o{ reviews : "rated_in"

    bookings ||--|{ booking_services : "contains"
    services ||--o{ booking_services : "referenced_by"

    bookings ||--o{ payments : "paid_via"
    bookings ||--o{ refunds : "associated_with"
    bookings ||--o| reviews : "reviewed_by"
    bookings ||--o{ bookings : "rescheduled_from"

    payments ||--o{ refunds : "refunded_by"

    users {
        uuid id PK
        varchar full_name
        varchar email UK
        varchar phone UK
        text password_hash
        user_role role
        varchar gender
        text avatar_s3_key
        text avatar_url
        varchar preferred_hair_type
        boolean is_active
        boolean email_verified
        text password_reset_token_hash
        timestamptz password_reset_expires_at
        timestamptz last_login_at
        timestamptz deleted_at
        timestamptz created_at
        timestamptz updated_at
    }

    face_analysis {
        uuid id PK
        uuid user_id FK
        text image_s3_key
        text image_url
        face_shape_type detected_face_shape
        numeric confidence_score
        jsonb facial_proportions
        jsonb hair_characteristics
        jsonb analysis_metadata
        boolean consent_given
        timestamptz consent_at
        timestamptz deleted_at
        timestamptz created_at
    }

    hairstyles {
        uuid id PK
        varchar name UK
        varchar slug UK
        text description
        text image_s3_key
        text image_url
        face_shape_type_arr suitable_face_shapes
        text_arr suitable_hair_types
        hair_length_type hair_length
        hairstyle_category category
        varchar maintenance_level
        boolean is_trending
        boolean is_active
        timestamptz deleted_at
        timestamptz created_at
        timestamptz updated_at
    }

    ai_recommendations {
        uuid id PK
        uuid face_analysis_id FK
        uuid user_id FK
        uuid hairstyle_id FK
        numeric match_score
        smallint rank_order
        text explanation
        jsonb matching_factors
        boolean is_selected
        timestamptz created_at
    }

    favorite_hairstyles {
        uuid id PK
        uuid user_id FK
        uuid hairstyle_id FK
        uuid face_analysis_id FK
        text notes
        timestamptz created_at
    }

    services {
        uuid id PK
        varchar name UK
        text description
        numeric price
        char currency
        integer duration_minutes
        varchar category
        boolean is_active
        integer display_order
        timestamptz deleted_at
        timestamptz created_at
        timestamptz updated_at
    }

    barbers {
        uuid id PK
        varchar full_name
        varchar email UK
        varchar phone UK
        text bio
        smallint experience_years
        text_arr specializations
        text profile_image_s3_key
        text profile_image_url
        numeric average_rating
        integer total_reviews
        boolean is_active
        timestamptz deleted_at
        timestamptz created_at
        timestamptz updated_at
    }

    barber_availability {
        uuid id PK
        uuid barber_id FK
        smallint day_of_week
        date specific_date
        time start_time
        time end_time
        boolean is_available
        varchar notes
        timestamptz created_at
        timestamptz updated_at
    }

    bookings {
        uuid id PK
        varchar booking_reference UK
        uuid user_id FK
        uuid barber_id FK
        uuid hairstyle_id FK
        uuid face_analysis_id FK
        uuid rescheduled_from_booking_id FK
        date booking_date
        timestamptz booking_start
        timestamptz booking_end
        integer total_duration_minutes
        numeric subtotal_amount
        numeric discount_amount
        numeric tax_amount
        numeric total_amount
        char currency
        payment_mode_type payment_mode
        booking_status status
        text customer_notes
        text cancellation_reason
        timestamptz cancelled_at
        timestamptz created_at
        timestamptz updated_at
    }

    booking_services {
        uuid id PK
        uuid booking_id FK
        uuid service_id FK
        varchar service_name_snapshot
        numeric service_price
        integer duration_minutes
        smallint quantity
        numeric line_total
        timestamptz created_at
    }

    payments {
        uuid id PK
        uuid booking_id FK
        uuid user_id FK
        varchar razorpay_order_id UK
        varchar razorpay_payment_id UK
        text razorpay_signature
        boolean signature_verified
        numeric amount
        char currency
        payment_method_type payment_method
        payment_status status
        varchar receipt_number UK
        varchar failure_code
        text failure_reason
        jsonb gateway_payload
        timestamptz paid_at
        timestamptz created_at
        timestamptz updated_at
    }

    refunds {
        uuid id PK
        uuid payment_id FK
        uuid booking_id FK
        varchar razorpay_refund_id UK
        numeric amount
        char currency
        text reason
        refund_status status
        jsonb gateway_payload
        timestamptz processed_at
        timestamptz created_at
        timestamptz updated_at
    }

    reviews {
        uuid id PK
        uuid booking_id FK_UK
        uuid user_id FK
        uuid barber_id FK
        smallint rating
        smallint hairstyle_satisfaction_rating
        text comment
        boolean is_published
        timestamptz deleted_at
        timestamptz created_at
        timestamptz updated_at
    }

    virtual_previews {
        uuid id PK
        uuid user_id FK
        uuid face_analysis_id FK
        uuid hairstyle_id FK
        text original_image_s3_key
        text original_image_url
        text preview_image_s3_key
        text preview_image_url
        jsonb preview_metadata
        boolean is_saved
        timestamptz deleted_at
        timestamptz created_at
        timestamptz updated_at
    }
```

## 2. Primary Key & Foreign Key Relationship Matrix

| Table | Primary Key | Foreign Keys | Referential Action | Cardinality / Purpose |
|---|---|---|---|---|
| `users` | `id (UUID)` | — | — | Core customer & admin identity table |
| `face_analysis` | `id (UUID)` | `user_id -> users(id)` | `ON DELETE CASCADE` | One user can have many face analyses |
| `hairstyles` | `id (UUID)` | — | — | Single-shop hairstyle catalogue |
| `ai_recommendations` | `id (UUID)` | `face_analysis_id -> face_analysis(id)`<br>`user_id -> users(id)`<br>`hairstyle_id -> hairstyles(id)` | `ON DELETE CASCADE`<br>`ON DELETE CASCADE`<br>`ON DELETE CASCADE` | Links an analysis to scored hairstyle suggestions (`UNIQUE(face_analysis_id, hairstyle_id)`) |
| `favorite_hairstyles` | `id (UUID)` | `user_id -> users(id)`<br>`hairstyle_id -> hairstyles(id)`<br>`face_analysis_id -> face_analysis(id)` | `ON DELETE CASCADE`<br>`ON DELETE CASCADE`<br>`ON DELETE SET NULL` | Many-to-many junction between users and saved hairstyles (`UNIQUE(user_id, hairstyle_id)`) |
| `services` | `id (UUID)` | — | — | Configurable grooming services & base INR pricing |
| `barbers` | `id (UUID)` | — | — | Individual barbers in the shop (single-shop model) |
| `barber_availability` | `id (UUID)` | `barber_id -> barbers(id)` | `ON DELETE CASCADE` | Recurring weekly hours or specific date overrides/leaves |
| `bookings` | `id (UUID)` | `user_id -> users(id)`<br>`barber_id -> barbers(id)`<br>`hairstyle_id -> hairstyles(id)`<br>`face_analysis_id -> face_analysis(id)`<br>`rescheduled_from_booking_id -> bookings(id)` | `ON DELETE RESTRICT`<br>`ON DELETE RESTRICT`<br>`ON DELETE SET NULL`<br>`ON DELETE SET NULL`<br>`ON DELETE SET NULL` | Central appointment record with GiST anti-overlap constraint |
| `booking_services` | `id (UUID)` | `booking_id -> bookings(id)`<br>`service_id -> services(id)` | `ON DELETE CASCADE`<br>`ON DELETE RESTRICT` | Line-item snapshot preserving service price & duration at booking time |
| `payments` | `id (UUID)` | `booking_id -> bookings(id)`<br>`user_id -> users(id)` | `ON DELETE RESTRICT`<br>`ON DELETE RESTRICT` | Razorpay order, transaction, signature verification, and receipt data |
| `refunds` | `id (UUID)` | `payment_id -> payments(id)`<br>`booking_id -> bookings(id)` | `ON DELETE RESTRICT`<br>`ON DELETE RESTRICT` | Full or partial Razorpay refunds against captured payments |
| `reviews` | `id (UUID)` | `booking_id -> bookings(id)` (`UNIQUE`)<br>`user_id -> users(id)`<br>`barber_id -> barbers(id)` | `ON DELETE CASCADE`<br>`ON DELETE CASCADE`<br>`ON DELETE CASCADE` | One customer review per completed booking; auto-updates barber rating stats |

## 3. Database Relationship & Design Explanation

1. **User Identity & AI Face Analysis (`users` -> `face_analysis`)**:
   A customer (`users`) uploads or captures face photos stored in AWS S3 (`image_s3_key`, `image_url`). Each upload produces a `face_analysis` record containing the classified `detected_face_shape` (`oval`, `round`, `square`, `heart`, `oblong`, `diamond`), `confidence_score`, and structured `JSONB` payloads for OpenCV/MediaPipe facial measurements (`facial_proportions`), hair attributes (`hair_characteristics`), and model diagnostics (`analysis_metadata`). Keeping `face_analysis` separate from `users` preserves full historical analysis logs.

2. **AI Recommendations & Favourites (`face_analysis`, `hairstyles` -> `ai_recommendations`, `favorite_hairstyles`)**:
   For each `face_analysis`, the recommendation engine ranks matching entries from `hairstyles` into `ai_recommendations` with `match_score`, `rank_order`, human-readable `explanation`, and `matching_factors` (`JSONB`). A composite unique constraint `(face_analysis_id, hairstyle_id)` prevents duplicate recommendations per scan. Customers can bookmark hairstyles into `favorite_hairstyles` (enforcing `UNIQUE (user_id, hairstyle_id)`), optionally keeping a reference to the `face_analysis` that prompted it.

3. **Single-Shop Barber Scheduling (`barbers` -> `barber_availability` -> `bookings`)**:
   Per requirements, there is no `shops` or multi-tenant barbershop entity—barbers belong directly to the application's single barbershop. `barber_availability` supports both recurring weekly shifts (`day_of_week` 0–6) and specific date exceptions/holidays (`specific_date`) via a mutually exclusive `CHECK` constraint.

4. **Appointment Booking & Double-Booking Prevention (`bookings`)**:
   `bookings` ties together the customer (`user_id`), chosen barber (`barber_id`), optional chosen hairstyle (`hairstyle_id`), optional `face_analysis_id`, and optional `rescheduled_from_booking_id` (self-referencing FK for clean auditability on reschedules).
   To guarantee **zero overlapping confirmed appointments for the same barber** even under concurrent requests, `bookings` uses PostgreSQL's `btree_gist` extension and a GiST `EXCLUDE` constraint:
   ```sql
   EXCLUDE USING gist (
       barber_id WITH =,
       tstzrange(booking_start, booking_end, '[)') WITH &&
   )
   WHERE (status IN ('confirmed', 'in_progress'))
   ```
   Cancelled, pending, or rescheduled bookings do not block slots.

5. **Configurable Service Pricing & Historical Price Preservation (`services` -> `booking_services`)**:
   Administrators manage live catalog prices and active flags in `services` (`NUMERIC(10,2)`). When a customer creates an appointment, each selected service is copied into `booking_services` with `service_name_snapshot`, `service_price` (`NUMERIC(10,2)`), `duration_minutes`, `quantity`, and a persisted generated column `line_total = service_price * quantity`. Because `booking_services` snapshots the price and `bookings` stores `subtotal_amount`, `discount_amount`, `tax_amount`, and `total_amount`, future price edits or service deactivations in `services` never mutate historical booking totals or receipts.

6. **Razorpay Payments & Refunds (`bookings` -> `payments` -> `refunds`)**:
   A booking may have one or more payment attempts in `payments` (e.g., an initial failed UPI attempt followed by a successful card payment). Each record tracks `razorpay_order_id` (`UNIQUE`), `razorpay_payment_id` (`UNIQUE`), `razorpay_signature`, `signature_verified`, `payment_method`, `status`, `receipt_number` (`UNIQUE`), and raw `gateway_payload` (`JSONB`). `refunds` links to both `payment_id` and `booking_id` to support full or partial refunds cleanly.

7. **Post-Completion Reviews & Rating Aggregation (`bookings`, `barbers` -> `reviews`)**:
   `reviews.booking_id` is `UNIQUE`, guaranteeing at most one review per booking. A database trigger enforces that only bookings with `status = 'completed'` can be reviewed, and a second trigger recalculates `barbers.average_rating` and `barbers.total_reviews` whenever published reviews change.
