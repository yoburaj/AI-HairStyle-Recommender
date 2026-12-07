-- ============================================================================
-- AI-Powered Hairstyle Recommendation & Booking Application
-- Production SQL Queries: Service Listing, Price Calculation & Scheduling
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. List All Active Grooming Services (Customer Service Catalogue)
-- ----------------------------------------------------------------------------
SELECT
    id,
    name,
    description,
    price,
    currency,
    duration_minutes,
    category
FROM services
WHERE is_active = TRUE
ORDER BY display_order ASC, name ASC;

-- ----------------------------------------------------------------------------
-- 2. Dynamic Booking Price & Duration Calculation for Selected Services
--    Example: Premium Haircut (₹250) + Beard Trimming (₹100) + Hair Wash (₹100)
--    Returns line items + subtotal (₹450.00) + total duration (80 min)
-- ----------------------------------------------------------------------------
WITH selected_services AS (
    SELECT
        s.id AS service_id,
        s.name,
        s.price,
        s.duration_minutes,
        1::smallint AS quantity,
        (s.price * 1)::numeric(10,2) AS line_total
    FROM services s
    WHERE s.is_active = TRUE
      AND s.id = ANY(ARRAY[
          '22222222-2222-2222-2222-222222222202'::uuid, -- Premium Haircut (250)
          '22222222-2222-2222-2222-222222222204'::uuid, -- Beard Trimming (100)
          '22222222-2222-2222-2222-222222222206'::uuid  -- Hair Wash (100)
      ])
)
SELECT
    service_id,
    name AS selected_service,
    price AS unit_price,
    duration_minutes,
    quantity,
    line_total,
    SUM(line_total) OVER () AS subtotal_amount,
    SUM(duration_minutes * quantity) OVER () AS total_duration_minutes
FROM selected_services
ORDER BY name;

-- Aggregate summary only (used by booking checkout endpoint):
SELECT
    COUNT(*) AS service_count,
    COALESCE(SUM(s.price), 0.00)::numeric(10,2) AS subtotal_amount,
    COALESCE(SUM(s.duration_minutes), 0) AS total_duration_minutes
FROM services s
WHERE s.is_active = TRUE
  AND s.id = ANY(ARRAY[
      '22222222-2222-2222-2222-222222222202'::uuid,
      '22222222-2222-2222-2222-222222222204'::uuid,
      '22222222-2222-2222-2222-222222222206'::uuid
  ]);

-- ----------------------------------------------------------------------------
-- 3. Historical Booking Price Breakdown & Receipt View
--    Reads snapshot prices from booking_services, NOT live services.price
-- ----------------------------------------------------------------------------
SELECT
    b.booking_reference,
    b.booking_date,
    b.booking_start,
    b.booking_end,
    b.status AS booking_status,
    u.full_name AS customer_name,
    br.full_name AS barber_name,
    h.name AS selected_hairstyle,
    bs.service_name_snapshot AS service_name,
    bs.service_price AS booked_unit_price,
    bs.duration_minutes AS booked_duration_minutes,
    bs.quantity,
    bs.line_total,
    b.subtotal_amount,
    b.discount_amount,
    b.tax_amount,
    b.total_amount,
    p.receipt_number,
    p.razorpay_order_id,
    p.razorpay_payment_id,
    p.payment_method,
    p.status AS payment_status,
    p.paid_at
FROM bookings b
JOIN users u ON u.id = b.user_id
JOIN barbers br ON br.id = b.barber_id
LEFT JOIN hairstyles h ON h.id = b.hairstyle_id
JOIN booking_services bs ON bs.booking_id = b.id
LEFT JOIN payments p ON p.booking_id = b.id AND p.status IN ('captured', 'refunded', 'partially_refunded')
WHERE b.id = '77777777-7777-7777-7777-777777777701'
ORDER BY bs.created_at ASC;

-- ----------------------------------------------------------------------------
-- 4. Admin Service Price Configuration Update (Safe for Historical Bookings)
--    Updating Premium Haircut to ₹300 only affects NEW bookings;
--    BK-20261207-0001 still retains ₹250.00 in booking_services.
-- ----------------------------------------------------------------------------
-- UPDATE services
--    SET price = 300.00
--  WHERE id = '22222222-2222-2222-2222-222222222202';

-- ----------------------------------------------------------------------------
-- 5. Filter Hairstyle Catalogue by Face Shape, Hair Type & Category
-- ----------------------------------------------------------------------------
SELECT
    id,
    name,
    category,
    hair_length,
    suitable_face_shapes,
    suitable_hair_types,
    maintenance_level,
    image_url
FROM hairstyles
WHERE is_active = TRUE
  AND 'round'::face_shape_type = ANY(suitable_face_shapes)
  AND 'wavy' = ANY(suitable_hair_types)
ORDER BY is_trending DESC, name ASC;

-- ----------------------------------------------------------------------------
-- 6. Fetch AI Hairstyle Recommendations for a Face Analysis Scan
-- ----------------------------------------------------------------------------
SELECT
    ar.rank_order,
    ar.match_score,
    ar.explanation,
    ar.matching_factors,
    ar.is_selected,
    h.id AS hairstyle_id,
    h.name AS hairstyle_name,
    h.category,
    h.hair_length,
    h.image_url,
    fa.detected_face_shape,
    fa.confidence_score
FROM ai_recommendations ar
JOIN face_analysis fa ON fa.id = ar.face_analysis_id
JOIN hairstyles h ON h.id = ar.hairstyle_id
WHERE ar.face_analysis_id = '55555555-5555-5555-5555-555555555501'
ORDER BY ar.rank_order ASC;

-- ----------------------------------------------------------------------------
-- 7. Check Barber Availability & Slot Conflict Before Booking Confirmation
--    Checks both: (a) date override / weekly shift window, (b) no overlapping
--    confirmed/in-progress booking in tstzrange.
-- ----------------------------------------------------------------------------
WITH requested_slot AS (
    SELECT
        '44444444-4444-4444-4444-444444444401'::uuid AS barber_id,
        '2026-12-08 11:30:00+05:30'::timestamptz AS slot_start,
        '2026-12-08 12:30:00+05:30'::timestamptz AS slot_end
),
effective_schedule AS (
    SELECT
        ba.barber_id,
        ba.is_available,
        ba.start_time,
        ba.end_time,
        CASE WHEN ba.specific_date IS NOT NULL THEN 1 ELSE 2 END AS precedence
    FROM barber_availability ba
    CROSS JOIN requested_slot rs
    WHERE ba.barber_id = rs.barber_id
      AND (
          ba.specific_date = (rs.slot_start AT TIME ZONE 'Asia/Kolkata')::date
          OR ba.day_of_week = EXTRACT(DOW FROM (rs.slot_start AT TIME ZONE 'Asia/Kolkata'))::smallint
      )
    ORDER BY precedence ASC
    LIMIT 1
)
SELECT
    rs.barber_id,
    rs.slot_start,
    rs.slot_end,
    COALESCE(es.is_available, FALSE) AS barber_working_that_day,
    (
        COALESCE(es.is_available, FALSE)
        AND (rs.slot_start AT TIME ZONE 'Asia/Kolkata')::time >= es.start_time
        AND (rs.slot_end AT TIME ZONE 'Asia/Kolkata')::time <= es.end_time
    ) AS within_shift_hours,
    NOT EXISTS (
        SELECT 1
        FROM bookings b
        WHERE b.barber_id = rs.barber_id
          AND b.status IN ('confirmed', 'in_progress')
          AND tstzrange(b.booking_start, b.booking_end, '[)') && tstzrange(rs.slot_start, rs.slot_end, '[)')
    ) AS no_conflicting_booking
FROM requested_slot rs
LEFT JOIN effective_schedule es ON es.barber_id = rs.barber_id;
