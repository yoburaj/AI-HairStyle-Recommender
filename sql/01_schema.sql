-- ============================================================================
-- AI-Powered Hairstyle Recommendation & Booking Application
-- PostgreSQL Production Schema (PostgreSQL 14+)
-- Single-Shop Barbershop Architecture
-- ============================================================================

-- Extensions
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- ============================================================================
-- Custom ENUM Types
-- ============================================================================

CREATE TYPE user_role AS ENUM ('customer', 'admin');

CREATE TYPE face_shape_type AS ENUM (
    'oval',
    'round',
    'square',
    'heart',
    'oblong',
    'diamond'
);

CREATE TYPE hairstyle_category AS ENUM (
    'classic',
    'modern',
    'fade',
    'short',
    'medium',
    'long',
    'trending'
);

CREATE TYPE hair_length_type AS ENUM ('short', 'medium', 'long');

CREATE TYPE booking_status AS ENUM (
    'pending',
    'confirmed',
    'in_progress',
    'completed',
    'cancelled',
    'rescheduled',
    'no_show'
);

CREATE TYPE payment_mode_type AS ENUM ('online', 'pay_later');

CREATE TYPE payment_method_type AS ENUM (
    'upi',
    'card',
    'netbanking',
    'wallet',
    'emi'
);

CREATE TYPE payment_status AS ENUM (
    'created',
    'pending',
    'authorized',
    'captured',
    'failed',
    'refunded',
    'partially_refunded'
);

CREATE TYPE refund_status AS ENUM ('pending', 'processed', 'failed');

-- ============================================================================
-- Utility Trigger Function: Auto-update updated_at
-- ============================================================================

CREATE OR REPLACE FUNCTION fn_set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- 1. users (Module 1: User Management)
-- ============================================================================

CREATE TABLE users (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name           VARCHAR(120) NOT NULL,
    email               VARCHAR(255) NOT NULL UNIQUE,
    phone               VARCHAR(20) UNIQUE,
    password_hash       TEXT NOT NULL,
    role                user_role NOT NULL DEFAULT 'customer',
    gender              VARCHAR(30),
    avatar_s3_key       TEXT,
    avatar_url          TEXT,
    preferred_hair_type VARCHAR(50),
    is_active                   BOOLEAN NOT NULL DEFAULT TRUE,
    email_verified              BOOLEAN NOT NULL DEFAULT FALSE,
    password_reset_token_hash   TEXT,
    password_reset_expires_at   TIMESTAMPTZ,
    last_login_at               TIMESTAMPTZ,
    deleted_at                  TIMESTAMPTZ,
    created_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_role_active ON users (role, is_active) WHERE deleted_at IS NULL;

CREATE TRIGGER trg_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at();

-- ============================================================================
-- 2. face_analysis (Module 2: AI Face Analysis)
-- ============================================================================

CREATE TABLE face_analysis (
    id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id              UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    image_s3_key         TEXT NOT NULL,
    image_url            TEXT NOT NULL,
    detected_face_shape  face_shape_type NOT NULL,
    confidence_score     NUMERIC(5,4) NOT NULL CHECK (confidence_score >= 0 AND confidence_score <= 1),
    facial_proportions   JSONB NOT NULL DEFAULT '{}'::jsonb,
    hair_characteristics JSONB NOT NULL DEFAULT '{}'::jsonb,
    analysis_metadata    JSONB NOT NULL DEFAULT '{}'::jsonb,
    consent_given        BOOLEAN NOT NULL DEFAULT TRUE CHECK (consent_given = TRUE),
    consent_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at           TIMESTAMPTZ,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_face_analysis_user_created ON face_analysis (user_id, created_at DESC) WHERE deleted_at IS NULL;
CREATE INDEX idx_face_analysis_shape ON face_analysis (detected_face_shape);
CREATE INDEX idx_face_analysis_proportions_gin ON face_analysis USING gin (facial_proportions);
CREATE INDEX idx_face_analysis_hair_gin ON face_analysis USING gin (hair_characteristics);

-- ============================================================================
-- 3. hairstyles (Module 4: Hairstyle Catalogue)
-- ============================================================================

CREATE TABLE hairstyles (
    id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name                 VARCHAR(150) NOT NULL UNIQUE,
    slug                 VARCHAR(160) NOT NULL UNIQUE,
    description          TEXT NOT NULL,
    image_s3_key         TEXT NOT NULL,
    image_url            TEXT NOT NULL,
    suitable_face_shapes face_shape_type[] NOT NULL CHECK (cardinality(suitable_face_shapes) > 0),
    suitable_hair_types  TEXT[] NOT NULL CHECK (cardinality(suitable_hair_types) > 0),
    hair_length          hair_length_type NOT NULL,
    category             hairstyle_category NOT NULL,
    maintenance_level    VARCHAR(30) NOT NULL DEFAULT 'medium'
                             CHECK (maintenance_level IN ('low', 'medium', 'high')),
    is_trending          BOOLEAN NOT NULL DEFAULT FALSE,
    is_active            BOOLEAN NOT NULL DEFAULT TRUE,
    deleted_at           TIMESTAMPTZ,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_hairstyles_category_active ON hairstyles (category, is_active);
CREATE INDEX idx_hairstyles_length_active ON hairstyles (hair_length, is_active);
CREATE INDEX idx_hairstyles_trending ON hairstyles (is_trending) WHERE is_active = TRUE;
CREATE INDEX idx_hairstyles_face_shapes_gin ON hairstyles USING gin (suitable_face_shapes);
CREATE INDEX idx_hairstyles_hair_types_gin ON hairstyles USING gin (suitable_hair_types);

CREATE TRIGGER trg_hairstyles_updated_at
    BEFORE UPDATE ON hairstyles
    FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at();

-- ============================================================================
-- 4. ai_recommendations (Module 3: AI Hairstyle Recommendation)
-- ============================================================================

CREATE TABLE ai_recommendations (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    face_analysis_id UUID NOT NULL REFERENCES face_analysis(id) ON DELETE CASCADE,
    user_id          UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    hairstyle_id     UUID NOT NULL REFERENCES hairstyles(id) ON DELETE CASCADE,
    match_score      NUMERIC(5,2) NOT NULL CHECK (match_score >= 0 AND match_score <= 100),
    rank_order       SMALLINT NOT NULL CHECK (rank_order > 0),
    explanation      TEXT NOT NULL,
    matching_factors JSONB NOT NULL DEFAULT '{}'::jsonb,
    is_selected      BOOLEAN NOT NULL DEFAULT FALSE,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_ai_rec_analysis_hairstyle UNIQUE (face_analysis_id, hairstyle_id)
);

CREATE INDEX idx_ai_rec_analysis_rank ON ai_recommendations (face_analysis_id, rank_order);
CREATE INDEX idx_ai_rec_user_created ON ai_recommendations (user_id, created_at DESC);

-- ============================================================================
-- 5. favorite_hairstyles (Module 3: Saved Favourites)
-- ============================================================================

CREATE TABLE favorite_hairstyles (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id          UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    hairstyle_id     UUID NOT NULL REFERENCES hairstyles(id) ON DELETE CASCADE,
    face_analysis_id UUID REFERENCES face_analysis(id) ON DELETE SET NULL,
    notes            TEXT,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_favorite_user_hairstyle UNIQUE (user_id, hairstyle_id)
);

CREATE INDEX idx_favorite_hairstyles_user ON favorite_hairstyles (user_id, created_at DESC);

-- ============================================================================
-- 6. services (Module 5: Grooming Services & Configurable Pricing)
-- ============================================================================

CREATE TABLE services (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name             VARCHAR(120) NOT NULL UNIQUE,
    description      TEXT NOT NULL,
    price            NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    currency         CHAR(3) NOT NULL DEFAULT 'INR',
    duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
    category         VARCHAR(60) NOT NULL DEFAULT 'grooming',
    is_active        BOOLEAN NOT NULL DEFAULT TRUE,
    display_order    INTEGER NOT NULL DEFAULT 0,
    deleted_at       TIMESTAMPTZ,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_services_active_order ON services (is_active, display_order, name);

CREATE TRIGGER trg_services_updated_at
    BEFORE UPDATE ON services
    FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at();

-- ============================================================================
-- 7. barbers (Module 6: Barber Selection - Single Shop)
-- ============================================================================

CREATE TABLE barbers (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name             VARCHAR(120) NOT NULL,
    email                 VARCHAR(255) UNIQUE,
    phone                 VARCHAR(20) NOT NULL UNIQUE,
    bio                   TEXT,
    experience_years      SMALLINT NOT NULL CHECK (experience_years >= 0),
    specializations       TEXT[] NOT NULL DEFAULT '{}',
    profile_image_s3_key  TEXT,
    profile_image_url     TEXT,
    average_rating        NUMERIC(3,2) NOT NULL DEFAULT 0.00
                              CHECK (average_rating >= 0 AND average_rating <= 5),
    total_reviews         INTEGER NOT NULL DEFAULT 0 CHECK (total_reviews >= 0),
    is_active             BOOLEAN NOT NULL DEFAULT TRUE,
    deleted_at            TIMESTAMPTZ,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_barbers_active_rating ON barbers (is_active, average_rating DESC);
CREATE INDEX idx_barbers_specializations_gin ON barbers USING gin (specializations);

CREATE TRIGGER trg_barbers_updated_at
    BEFORE UPDATE ON barbers
    FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at();

-- ============================================================================
-- 8. barber_availability (Module 6: Weekly Shifts & Date Overrides)
-- ============================================================================

CREATE TABLE barber_availability (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    barber_id     UUID NOT NULL REFERENCES barbers(id) ON DELETE CASCADE,
    day_of_week   SMALLINT CHECK (day_of_week BETWEEN 0 AND 6), -- 0=Sunday .. 6=Saturday
    specific_date DATE,
    start_time    TIME,
    end_time      TIME,
    is_available  BOOLEAN NOT NULL DEFAULT TRUE,
    notes         VARCHAR(255),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_avail_schedule_target CHECK (
        (day_of_week IS NOT NULL AND specific_date IS NULL)
        OR (day_of_week IS NULL AND specific_date IS NOT NULL)
    ),
    CONSTRAINT chk_avail_time_window CHECK (
        (is_available = FALSE AND ((start_time IS NULL AND end_time IS NULL) OR end_time > start_time))
        OR (is_available = TRUE AND start_time IS NOT NULL AND end_time IS NOT NULL AND end_time > start_time)
    )
);

CREATE UNIQUE INDEX uq_barber_avail_weekly
    ON barber_availability (barber_id, day_of_week, start_time)
    WHERE day_of_week IS NOT NULL;

CREATE UNIQUE INDEX uq_barber_avail_specific
    ON barber_availability (barber_id, specific_date, COALESCE(start_time, '00:00:00'::time))
    WHERE specific_date IS NOT NULL;

CREATE INDEX idx_barber_avail_lookup
    ON barber_availability (barber_id, day_of_week, specific_date);

CREATE TRIGGER trg_barber_availability_updated_at
    BEFORE UPDATE ON barber_availability
    FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at();

-- ============================================================================
-- 9. bookings (Module 7: Appointment Booking & Double-Booking Prevention)
-- ============================================================================

CREATE TABLE bookings (
    id                          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_reference           VARCHAR(30) NOT NULL UNIQUE,
    user_id                     UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    barber_id                   UUID NOT NULL REFERENCES barbers(id) ON DELETE RESTRICT,
    hairstyle_id                UUID REFERENCES hairstyles(id) ON DELETE SET NULL,
    face_analysis_id            UUID REFERENCES face_analysis(id) ON DELETE SET NULL,
    rescheduled_from_booking_id UUID REFERENCES bookings(id) ON DELETE SET NULL,
    booking_date                DATE NOT NULL,
    booking_start               TIMESTAMPTZ NOT NULL,
    booking_end                 TIMESTAMPTZ NOT NULL,
    total_duration_minutes      INTEGER NOT NULL CHECK (total_duration_minutes > 0),
    subtotal_amount             NUMERIC(10,2) NOT NULL CHECK (subtotal_amount >= 0),
    discount_amount             NUMERIC(10,2) NOT NULL DEFAULT 0.00 CHECK (discount_amount >= 0),
    tax_amount                  NUMERIC(10,2) NOT NULL DEFAULT 0.00 CHECK (tax_amount >= 0),
    total_amount                NUMERIC(10,2) NOT NULL CHECK (total_amount >= 0),
    currency                    CHAR(3) NOT NULL DEFAULT 'INR',
    payment_mode                payment_mode_type NOT NULL DEFAULT 'online',
    status                      booking_status NOT NULL DEFAULT 'pending',
    customer_notes              TEXT,
    cancellation_reason         TEXT,
    cancelled_at                TIMESTAMPTZ,
    created_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_booking_time_order CHECK (booking_end > booking_start),
    CONSTRAINT chk_booking_total_math CHECK (
        total_amount = subtotal_amount - discount_amount + tax_amount
    ),
    -- Prevent overlapping confirmed/in-progress appointments for the same barber
    CONSTRAINT excl_no_overlapping_barber_bookings EXCLUDE USING gist (
        barber_id WITH =,
        tstzrange(booking_start, booking_end, '[)') WITH &&
    ) WHERE (status IN ('confirmed', 'in_progress'))
);

CREATE INDEX idx_bookings_user_created ON bookings (user_id, created_at DESC);
CREATE INDEX idx_bookings_barber_date_status ON bookings (barber_id, booking_date, status);
CREATE INDEX idx_bookings_status_start ON bookings (status, booking_start);

CREATE TRIGGER trg_bookings_updated_at
    BEFORE UPDATE ON bookings
    FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at();

-- ============================================================================
-- 10. booking_services (Historical Price & Duration Snapshot)
-- ============================================================================

CREATE TABLE booking_services (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_id            UUID NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    service_id            UUID NOT NULL REFERENCES services(id) ON DELETE RESTRICT,
    service_name_snapshot VARCHAR(120) NOT NULL,
    service_price         NUMERIC(10,2) NOT NULL CHECK (service_price >= 0),
    duration_minutes      INTEGER NOT NULL CHECK (duration_minutes > 0),
    quantity              SMALLINT NOT NULL DEFAULT 1 CHECK (quantity > 0),
    line_total            NUMERIC(10,2) GENERATED ALWAYS AS (service_price * quantity) STORED,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_booking_service_item UNIQUE (booking_id, service_id)
);

CREATE INDEX idx_booking_services_booking ON booking_services (booking_id);
CREATE INDEX idx_booking_services_service ON booking_services (service_id);

-- ============================================================================
-- 11. payments (Module 8: Razorpay Payment Integration)
-- ============================================================================

CREATE TABLE payments (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_id          UUID NOT NULL REFERENCES bookings(id) ON DELETE RESTRICT,
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    razorpay_order_id   VARCHAR(100) NOT NULL UNIQUE,
    razorpay_payment_id VARCHAR(100) UNIQUE,
    razorpay_signature  TEXT,
    signature_verified  BOOLEAN NOT NULL DEFAULT FALSE,
    amount              NUMERIC(10,2) NOT NULL CHECK (amount > 0),
    currency            CHAR(3) NOT NULL DEFAULT 'INR',
    payment_method      payment_method_type,
    status              payment_status NOT NULL DEFAULT 'created',
    receipt_number      VARCHAR(60) NOT NULL UNIQUE,
    failure_code        VARCHAR(100),
    failure_reason      TEXT,
    gateway_payload     JSONB NOT NULL DEFAULT '{}'::jsonb,
    paid_at             TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_payments_booking_status ON payments (booking_id, status);
CREATE INDEX idx_payments_user_created ON payments (user_id, created_at DESC);
CREATE INDEX idx_payments_status ON payments (status);

CREATE TRIGGER trg_payments_updated_at
    BEFORE UPDATE ON payments
    FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at();

-- ============================================================================
-- 12. refunds (Module 8: Razorpay Refund Tracking)
-- ============================================================================

CREATE TABLE refunds (
    id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    payment_id         UUID NOT NULL REFERENCES payments(id) ON DELETE RESTRICT,
    booking_id         UUID NOT NULL REFERENCES bookings(id) ON DELETE RESTRICT,
    razorpay_refund_id VARCHAR(100) UNIQUE,
    amount             NUMERIC(10,2) NOT NULL CHECK (amount > 0),
    currency           CHAR(3) NOT NULL DEFAULT 'INR',
    reason             TEXT NOT NULL,
    status             refund_status NOT NULL DEFAULT 'pending',
    gateway_payload    JSONB NOT NULL DEFAULT '{}'::jsonb,
    processed_at       TIMESTAMPTZ,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_refunds_payment ON refunds (payment_id);
CREATE INDEX idx_refunds_booking ON refunds (booking_id);

CREATE TRIGGER trg_refunds_updated_at
    BEFORE UPDATE ON refunds
    FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at();

-- ============================================================================
-- 13. reviews (Module 9: Reviews & Ratings)
-- ============================================================================

CREATE TABLE reviews (
    id                            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_id                    UUID NOT NULL UNIQUE REFERENCES bookings(id) ON DELETE CASCADE,
    user_id                       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    barber_id                     UUID NOT NULL REFERENCES barbers(id) ON DELETE CASCADE,
    rating                        SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    hairstyle_satisfaction_rating SMALLINT CHECK (hairstyle_satisfaction_rating BETWEEN 1 AND 5),
    comment                       TEXT,
    is_published                  BOOLEAN NOT NULL DEFAULT TRUE,
    deleted_at                    TIMESTAMPTZ,
    created_at                    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at                    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================================================
-- 14. virtual_previews (Module 4: Virtual Hairstyle Preview)
-- ============================================================================

CREATE TABLE virtual_previews (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id               UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    face_analysis_id      UUID NOT NULL REFERENCES face_analysis(id) ON DELETE CASCADE,
    hairstyle_id          UUID NOT NULL REFERENCES hairstyles(id) ON DELETE CASCADE,
    original_image_s3_key TEXT NOT NULL,
    original_image_url    TEXT NOT NULL,
    preview_image_s3_key  TEXT NOT NULL,
    preview_image_url     TEXT NOT NULL,
    preview_metadata      JSONB NOT NULL DEFAULT '{}'::jsonb,
    is_saved              BOOLEAN NOT NULL DEFAULT TRUE,
    deleted_at            TIMESTAMPTZ,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_virtual_previews_user_saved
    ON virtual_previews (user_id, is_saved, created_at DESC)
    WHERE deleted_at IS NULL;

CREATE TRIGGER trg_virtual_previews_updated_at
    BEFORE UPDATE ON virtual_previews
    FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at();

CREATE INDEX idx_reviews_barber_published ON reviews (barber_id, is_published, created_at DESC);
CREATE INDEX idx_reviews_user ON reviews (user_id, created_at DESC);

CREATE TRIGGER trg_reviews_updated_at
    BEFORE UPDATE ON reviews
    FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at();

-- ============================================================================
-- Domain Integrity Triggers for Reviews & Barber Rating Aggregates
-- ============================================================================

CREATE OR REPLACE FUNCTION fn_validate_review_booking()
RETURNS TRIGGER AS $$
DECLARE
    v_booking RECORD;
BEGIN
    SELECT user_id, barber_id, status
      INTO v_booking
      FROM bookings
     WHERE id = NEW.booking_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Booking % does not exist', NEW.booking_id;
    END IF;

    IF v_booking.status <> 'completed' THEN
        RAISE EXCEPTION 'Only completed bookings can be reviewed (current status: %)', v_booking.status;
    END IF;

    IF v_booking.user_id <> NEW.user_id THEN
        RAISE EXCEPTION 'Review user_id (%) does not match booking user_id (%)', NEW.user_id, v_booking.user_id;
    END IF;

    IF v_booking.barber_id <> NEW.barber_id THEN
        RAISE EXCEPTION 'Review barber_id (%) does not match booking barber_id (%)', NEW.barber_id, v_booking.barber_id;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_reviews_validate_booking
    BEFORE INSERT OR UPDATE ON reviews
    FOR EACH ROW EXECUTE FUNCTION fn_validate_review_booking();

CREATE OR REPLACE FUNCTION fn_refresh_barber_rating_stats()
RETURNS TRIGGER AS $$
DECLARE
    v_barber_id UUID;
BEGIN
    v_barber_id := COALESCE(NEW.barber_id, OLD.barber_id);

    UPDATE barbers b
       SET average_rating = COALESCE((
               SELECT ROUND(AVG(r.rating)::numeric, 2)
                 FROM reviews r
                WHERE r.barber_id = v_barber_id
                  AND r.is_published = TRUE
                  AND r.deleted_at IS NULL
           ), 0.00),
           total_reviews = (
               SELECT COUNT(*)
                 FROM reviews r
                WHERE r.barber_id = v_barber_id
                  AND r.is_published = TRUE
                  AND r.deleted_at IS NULL
           )
     WHERE b.id = v_barber_id;

    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_reviews_refresh_barber_stats
    AFTER INSERT OR UPDATE OR DELETE ON reviews
    FOR EACH ROW EXECUTE FUNCTION fn_refresh_barber_rating_stats();
