-- ============================================================================
-- AI-Powered Hairstyle Recommendation & Booking Application
-- Sample Seed Data Script
-- ============================================================================

BEGIN;

-- ============================================================================
-- 1. Users (1 Admin, 2 Customers)
-- ============================================================================

INSERT INTO users (id, full_name, email, phone, password_hash, role, gender, preferred_hair_type, is_active, email_verified)
VALUES
    ('11111111-1111-1111-1111-111111111101', 'Rajesh Sharma', 'raj@gmail.com', '+919800000001', '$2b$12$DNdxVLfaePef1SBq769wm.gwZv1ubkjP/XXg62Dwk5WSEfA4aCVwy', 'admin', 'male', 'straight', TRUE, TRUE),
    ('11111111-1111-1111-1111-111111111102', 'Aarav Mehta', 'aarav.mehta@example.in', '+919820112233', '$2b$12$exampleCustomerHashReplaceInProd000000000000000002', 'customer', 'male', 'wavy', TRUE, TRUE),
    ('11111111-1111-1111-1111-111111111103', 'Vikram Nair', 'vikram.nair@example.in', '+919845667788', '$2b$12$exampleCustomerHashReplaceInProd000000000000000003', 'customer', 'male', 'curly', TRUE, TRUE);

-- ============================================================================
-- 2. Grooming Services & Pricing (INR - Exact Sample Catalog)
-- ============================================================================

INSERT INTO services (id, name, description, price, currency, duration_minutes, category, is_active, display_order)
VALUES
    ('22222222-2222-2222-2222-222222222201', 'Normal Haircut',    'Regular haircut',                  150.00, 'INR', 30, 'haircut',   TRUE, 1),
    ('22222222-2222-2222-2222-222222222202', 'Premium Haircut',   'Professional styled haircut',      250.00, 'INR', 45, 'haircut',   TRUE, 2),
    ('22222222-2222-2222-2222-222222222203', 'Hair Styling',      'Hair styling with products',       200.00, 'INR', 30, 'styling',   TRUE, 3),
    ('22222222-2222-2222-2222-222222222204', 'Beard Trimming',    'Beard shaping and trimming',       100.00, 'INR', 20, 'beard',     TRUE, 4),
    ('22222222-2222-2222-2222-222222222205', 'Haircut + Beard',   'Haircut and beard trimming combo', 220.00, 'INR', 45, 'combo',     TRUE, 5),
    ('22222222-2222-2222-2222-222222222206', 'Hair Wash',         'Hair wash and conditioning',       100.00, 'INR', 15, 'hair_care', TRUE, 6),
    ('22222222-2222-2222-2222-222222222207', 'Hair Colouring',    'Hair colouring service',           500.00, 'INR', 60, 'colouring', TRUE, 7),
    ('22222222-2222-2222-2222-222222222208', 'Facial',            'Basic facial grooming',            350.00, 'INR', 45, 'facial',    TRUE, 8),
    ('22222222-2222-2222-2222-222222222209', 'Head Massage',      'Relaxing head massage',            200.00, 'INR', 20, 'massage',   TRUE, 9);

-- ============================================================================
-- 3. Hairstyle Catalogue (All 7 Categories & All 6 Face Shapes)
-- ============================================================================

INSERT INTO hairstyles (
    id, name, slug, description, image_s3_key, image_url,
    suitable_face_shapes, suitable_hair_types, hair_length, category,
    maintenance_level, is_trending, is_active
)
VALUES
    (
        '33333333-3333-3333-3333-333333333301',
        'Classic Side Part',
        'classic-side-part',
        'Timeless tapered sides with a clean, structured side-parted top suitable for formal and everyday wear.',
        'hairstyles/classic-side-part.jpg',
        '/hairstyles/classic-side-part.jpg',
        ARRAY['oval', 'square', 'diamond']::face_shape_type[],
        ARRAY['straight', 'wavy'],
        'medium',
        'classic',
        'low',
        FALSE,
        TRUE
    ),
    (
        '33333333-3333-3333-3333-333333333302',
        'Textured Quiff',
        'textured-quiff',
        'Voluminous brushed-up front with tapered sides that adds vertical length and sharp definition.',
        'hairstyles/textured-quiff.jpg',
        '/hairstyles/textured-quiff.jpg',
        ARRAY['round', 'oval', 'square']::face_shape_type[],
        ARRAY['straight', 'wavy', 'thick'],
        'medium',
        'modern',
        'medium',
        TRUE,
        TRUE
    ),
    (
        '33333333-3333-3333-3333-333333333303',
        'Mid Skin Fade with Crop',
        'mid-skin-fade-crop',
        'Crisp mid-level skin fade blended seamlessly into a textured French crop on top.',
        'hairstyles/mid-skin-fade-crop.jpg',
        '/hairstyles/mid-skin-fade-crop.jpg',
        ARRAY['oval', 'square', 'heart', 'diamond']::face_shape_type[],
        ARRAY['straight', 'wavy', 'curly'],
        'short',
        'fade',
        'medium',
        TRUE,
        TRUE
    ),
    (
        '33333333-3333-3333-3333-333333333304',
        'Crew Cut',
        'crew-cut',
        'Clean, low-maintenance short cut with neat graduation around the crown and temples.',
        'hairstyles/crew-cut.jpg',
        '/hairstyles/crew-cut.jpg',
        ARRAY['oval', 'square', 'round']::face_shape_type[],
        ARRAY['straight', 'wavy', 'coily'],
        'short',
        'short',
        'low',
        FALSE,
        TRUE
    ),
    (
        '33333333-3333-3333-3333-333333333305',
        'Layered Pompadour',
        'layered-pompadour',
        'Medium-length layered top swept back with balanced side volume to soften angular features.',
        'hairstyles/layered-pompadour.jpg',
        '/hairstyles/layered-pompadour.jpg',
        ARRAY['round', 'oval', 'heart']::face_shape_type[],
        ARRAY['straight', 'wavy'],
        'medium',
        'medium',
        'high',
        FALSE,
        TRUE
    ),
    (
        '33333333-3333-3333-3333-333333333306',
        'Shoulder-Length Textured Flow',
        'shoulder-length-textured-flow',
        'Natural layered flow with soft framing around the jawline, ideal for elongated or diamond proportions.',
        'hairstyles/shoulder-length-flow.jpg',
        '/hairstyles/shoulder-length-textured-flow.jpg',
        ARRAY['oblong', 'diamond', 'oval']::face_shape_type[],
        ARRAY['wavy', 'curly', 'straight'],
        'long',
        'long',
        'medium',
        FALSE,
        TRUE
    ),
    (
        '33333333-3333-3333-3333-333333333307',
        'Tapered Curly Fringe',
        'tapered-curly-fringe',
        'Trending low-tapered sides with natural curl definition falling forward across the forehead.',
        'hairstyles/tapered-curly-fringe.jpg',
        '/hairstyles/tapered-curly-fringe.jpg',
        ARRAY['heart', 'oblong', 'oval', 'diamond']::face_shape_type[],
        ARRAY['curly', 'wavy'],
        'medium',
        'trending',
        'medium',
        TRUE,
        TRUE
    );

-- ============================================================================
-- 4. Barbers & Availability (Single-Shop)
-- ============================================================================

INSERT INTO barbers (id, full_name, email, phone, bio, experience_years, specializations, profile_image_s3_key, profile_image_url, is_active)
VALUES
    (
        '44444444-4444-4444-4444-444444444401',
        'Arjun Kapoor',
        'arjun.kapoor@smartbarber.in',
        '+919811112201',
        'Senior stylist specialising in precision skin fades, textured crops, and beard sculpting.',
        8,
        ARRAY['Fade Haircuts', 'Textured Quiff', 'Beard Styling'],
        'barbers/arjun-kapoor.jpg',
        'https://smartbarber-assets.s3.ap-south-1.amazonaws.com/barbers/arjun-kapoor.jpg',
        TRUE
    ),
    (
        '44444444-4444-4444-4444-444444444402',
        'Imran Siddiqui',
        'imran.siddiqui@smartbarber.in',
        '+919811112202',
        'Master barber known for classic scissor cuts, pompadours, and relaxing grooming rituals.',
        11,
        ARRAY['Classic Haircuts', 'Scissor Layering', 'Hair Colouring'],
        'barbers/imran-siddiqui.jpg',
        'https://smartbarber-assets.s3.ap-south-1.amazonaws.com/barbers/imran-siddiqui.jpg',
        TRUE
    ),
    (
        '44444444-4444-4444-4444-444444444403',
        'Karthik Rao',
        'karthik.rao@smartbarber.in',
        '+919811112203',
        'Curly and medium-length hair specialist focused on face-shape balancing styles.',
        5,
        ARRAY['Curly Hair Styling', 'Long Flow Cuts', 'Facial Grooming'],
        'barbers/karthik-rao.jpg',
        'https://smartbarber-assets.s3.ap-south-1.amazonaws.com/barbers/karthik-rao.jpg',
        TRUE
    );

-- Weekly recurring schedule for Arjun Kapoor (Tue-Sun, 10:00-20:00; Monday off)
INSERT INTO barber_availability (barber_id, day_of_week, start_time, end_time, is_available, notes)
VALUES
    ('44444444-4444-4444-4444-444444444401', 0, '10:00:00', '19:00:00', TRUE, 'Sunday hours'),
    ('44444444-4444-4444-4444-444444444401', 1, NULL,       NULL,       FALSE, 'Weekly off - Monday'),
    ('44444444-4444-4444-4444-444444444401', 2, '10:00:00', '20:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444401', 3, '10:00:00', '20:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444401', 4, '10:00:00', '20:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444401', 5, '10:00:00', '20:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444401', 6, '09:30:00', '21:00:00', TRUE, 'Saturday extended hours');

-- Date-specific holiday override for Arjun Kapoor
INSERT INTO barber_availability (barber_id, specific_date, start_time, end_time, is_available, notes)
VALUES
    ('44444444-4444-4444-4444-444444444401', '2026-12-25', NULL, NULL, FALSE, 'Public Holiday');

-- Weekly recurring schedule for Imran Siddiqui & Karthik Rao (Tue-Sun, Monday off)
INSERT INTO barber_availability (barber_id, day_of_week, start_time, end_time, is_available, notes)
VALUES
    ('44444444-4444-4444-4444-444444444402', 0, '10:00:00', '19:00:00', TRUE, 'Sunday hours'),
    ('44444444-4444-4444-4444-444444444402', 1, NULL,       NULL,       FALSE, 'Weekly off - Monday'),
    ('44444444-4444-4444-4444-444444444402', 2, '10:00:00', '20:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444402', 3, '10:00:00', '20:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444402', 4, '10:00:00', '20:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444402', 5, '10:00:00', '20:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444402', 6, '09:30:00', '21:00:00', TRUE, 'Saturday extended hours'),
    ('44444444-4444-4444-4444-444444444403', 0, '11:00:00', '19:00:00', TRUE, 'Sunday hours'),
    ('44444444-4444-4444-4444-444444444403', 1, NULL,       NULL,       FALSE, 'Weekly off - Monday'),
    ('44444444-4444-4444-4444-444444444403', 2, '11:00:00', '21:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444403', 3, '11:00:00', '21:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444403', 4, '11:00:00', '21:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444403', 5, '11:00:00', '21:00:00', TRUE, 'Regular shift'),
    ('44444444-4444-4444-4444-444444444403', 6, '10:00:00', '21:00:00', TRUE, 'Saturday extended hours');

-- ============================================================================
-- 5. Face Analysis, AI Recommendations & Favorites
-- ============================================================================

INSERT INTO face_analysis (
    id, user_id, image_s3_key, image_url, detected_face_shape, confidence_score,
    facial_proportions, hair_characteristics, analysis_metadata
)
VALUES
    (
        '55555555-5555-5555-5555-555555555501',
        '11111111-1111-1111-1111-111111111102',
        'face-scans/11111111-1111-1111-1111-111111111102/scan-01.jpg',
        'https://smartbarber-assets.s3.ap-south-1.amazonaws.com/face-scans/11111111-1111-1111-1111-111111111102/scan-01.jpg',
        'round',
        0.9340,
        '{
          "face_length_mm": 182.4,
          "cheekbone_width_mm": 149.2,
          "forehead_width_mm": 132.5,
          "jawline_width_mm": 134.8,
          "length_to_width_ratio": 1.22,
          "jaw_angle_deg": 132.5
        }'::jsonb,
        '{
          "hair_type": "wavy",
          "density": "high",
          "current_length": "medium",
          "hairline": "rounded"
        }'::jsonb,
        '{
          "engine": "mediapipe_face_mesh_v0.10",
          "opencv_lighting_score": 0.89,
          "landmarks_detected": 468
        }'::jsonb
    ),
    (
        '55555555-5555-5555-5555-555555555502',
        '11111111-1111-1111-1111-111111111103',
        'face-scans/11111111-1111-1111-1111-111111111103/scan-01.jpg',
        'https://smartbarber-assets.s3.ap-south-1.amazonaws.com/face-scans/11111111-1111-1111-1111-111111111103/scan-01.jpg',
        'diamond',
        0.9120,
        '{
          "face_length_mm": 194.0,
          "cheekbone_width_mm": 146.0,
          "forehead_width_mm": 121.0,
          "jawline_width_mm": 118.5,
          "length_to_width_ratio": 1.33,
          "jaw_angle_deg": 118.0
        }'::jsonb,
        '{
          "hair_type": "curly",
          "density": "medium",
          "current_length": "medium",
          "hairline": "widows_peak"
        }'::jsonb,
        '{
          "engine": "mediapipe_face_mesh_v0.10",
          "opencv_lighting_score": 0.92,
          "landmarks_detected": 468
        }'::jsonb
    );

INSERT INTO ai_recommendations (
    id, face_analysis_id, user_id, hairstyle_id, match_score, rank_order,
    explanation, matching_factors, is_selected
)
VALUES
    (
        '66666666-6666-6666-6666-666666666601',
        '55555555-5555-5555-5555-555555555501',
        '11111111-1111-1111-1111-111111111102',
        '33333333-3333-3333-3333-333333333302', -- Textured Quiff
        95.40,
        1,
        'Top volume elongates a round face shape while tapered sides add crisp structural angles to your wavy hair.',
        '{"face_shape_fit": 96, "hair_type_fit": 95, "maintenance_fit": 92}'::jsonb,
        TRUE
    ),
    (
        '66666666-6666-6666-6666-666666666602',
        '55555555-5555-5555-5555-555555555501',
        '11111111-1111-1111-1111-111111111102',
        '33333333-3333-3333-3333-333333333305', -- Layered Pompadour
        89.20,
        2,
        'Swept-back height balances wider cheekbones and works naturally with thick wavy texture.',
        '{"face_shape_fit": 90, "hair_type_fit": 92, "maintenance_fit": 82}'::jsonb,
        FALSE
    ),
    (
        '66666666-6666-6666-6666-666666666603',
        '55555555-5555-5555-5555-555555555502',
        '11111111-1111-1111-1111-111111111103',
        '33333333-3333-3333-3333-333333333307', -- Tapered Curly Fringe
        94.10,
        1,
        'Forward curly fringe adds width across a narrower forehead to balance prominent cheekbones.',
        '{"face_shape_fit": 95, "hair_type_fit": 97, "maintenance_fit": 90}'::jsonb,
        TRUE
    );

INSERT INTO favorite_hairstyles (user_id, hairstyle_id, face_analysis_id, notes)
VALUES
    ('11111111-1111-1111-1111-111111111102', '33333333-3333-3333-3333-333333333302', '55555555-5555-5555-5555-555555555501', 'Preferred style for upcoming wedding'),
    ('11111111-1111-1111-1111-111111111103', '33333333-3333-3333-3333-333333333307', '55555555-5555-5555-5555-555555555502', 'Ask barber to keep curls natural');

-- ============================================================================
-- 6. Bookings & Booking Services
--    Booking 1 matches Section 4 Example:
--    Premium Haircut (₹250) + Beard Trimming (₹100) + Hair Wash (₹100) = ₹450
-- ============================================================================

INSERT INTO bookings (
    id, booking_reference, user_id, barber_id, hairstyle_id, face_analysis_id,
    booking_date, booking_start, booking_end, total_duration_minutes,
    subtotal_amount, discount_amount, tax_amount, total_amount, currency, status, customer_notes
)
VALUES
    (
        '77777777-7777-7777-7777-777777777701',
        'BK-20261207-0001',
        '11111111-1111-1111-1111-111111111102',
        '44444444-4444-4444-4444-444444444401',
        '33333333-3333-3333-3333-333333333302', -- Textured Quiff
        '55555555-5555-5555-5555-555555555501',
        '2026-12-08',
        '2026-12-08 11:00:00+05:30',
        '2026-12-08 12:20:00+05:30',
        80,
        450.00, 0.00, 0.00, 450.00, 'INR',
        'confirmed',
        'Keep medium length on top as shown in Textured Quiff AI recommendation'
    ),
    (
        '77777777-7777-7777-7777-777777777702',
        'BK-20261205-0001',
        '11111111-1111-1111-1111-111111111103',
        '44444444-4444-4444-4444-444444444403',
        '33333333-3333-3333-3333-333333333307', -- Tapered Curly Fringe
        '55555555-5555-5555-5555-555555555502',
        '2026-12-05',
        '2026-12-05 16:00:00+05:30',
        '2026-12-05 17:05:00+05:30',
        65,
        420.00, 0.00, 0.00, 420.00, 'INR',
        'completed',
        'Combo cut plus relaxing head massage'
    ),
    (
        '77777777-7777-7777-7777-777777777703',
        'BK-20261206-0002',
        '11111111-1111-1111-1111-111111111102',
        '44444444-4444-4444-4444-444444444402',
        '33333333-3333-3333-3333-333333333301',
        NULL,
        '2026-12-06',
        '2026-12-06 14:00:00+05:30',
        '2026-12-06 14:45:00+05:30',
        45,
        350.00, 0.00, 0.00, 350.00, 'INR',
        'cancelled',
        'Rescheduled travel plan'
    );

UPDATE bookings
   SET cancellation_reason = 'Customer travel schedule changed',
       cancelled_at = '2026-12-06 09:15:00+05:30'
 WHERE id = '77777777-7777-7777-7777-777777777703';

INSERT INTO booking_services (booking_id, service_id, service_name_snapshot, service_price, duration_minutes, quantity)
VALUES
    -- Booking 1: Premium Haircut (250) + Beard Trimming (100) + Hair Wash (100) = 450
    ('77777777-7777-7777-7777-777777777701', '22222222-2222-2222-2222-222222222202', 'Premium Haircut', 250.00, 45, 1),
    ('77777777-7777-7777-7777-777777777701', '22222222-2222-2222-2222-222222222204', 'Beard Trimming',  100.00, 20, 1),
    ('77777777-7777-7777-7777-777777777701', '22222222-2222-2222-2222-222222222206', 'Hair Wash',       100.00, 15, 1),

    -- Booking 2: Haircut + Beard (220) + Head Massage (200) = 420
    ('77777777-7777-7777-7777-777777777702', '22222222-2222-2222-2222-222222222205', 'Haircut + Beard', 220.00, 45, 1),
    ('77777777-7777-7777-7777-777777777702', '22222222-2222-2222-2222-222222222209', 'Head Massage',    200.00, 20, 1),

    -- Booking 3 (cancelled): Facial (350)
    ('77777777-7777-7777-7777-777777777703', '22222222-2222-2222-2222-222222222208', 'Facial',          350.00, 45, 1);

-- ============================================================================
-- 7. Razorpay Payments & Refunds
-- ============================================================================

INSERT INTO payments (
    id, booking_id, user_id, razorpay_order_id, razorpay_payment_id,
    razorpay_signature, signature_verified, amount, currency,
    payment_method, status, receipt_number, gateway_payload, paid_at
)
VALUES
    (
        '88888888-8888-8888-8888-888888888801',
        '77777777-7777-7777-7777-777777777701',
        '11111111-1111-1111-1111-111111111102',
        'order_PQRstuv1234501',
        'pay_PQRstuv9988701',
        'hmac_sha256_verified_signature_sample_01',
        TRUE,
        450.00,
        'INR',
        'upi',
        'captured',
        'RCPT-20261207-0001',
        '{"upi_vpa": "aarav@okicici", "acquirer_data": {"rrn": "634112345678"}}'::jsonb,
        '2026-12-07 11:05:12+05:30'
    ),
    (
        '88888888-8888-8888-8888-888888888802',
        '77777777-7777-7777-7777-777777777702',
        '11111111-1111-1111-1111-111111111103',
        'order_ABCdefg1234502',
        'pay_ABCdefg9988702',
        'hmac_sha256_verified_signature_sample_02',
        TRUE,
        420.00,
        'INR',
        'card',
        'captured',
        'RCPT-20261205-0001',
        '{"card_network": "Visa", "last4": "4242", "issuer": "HDFC"}'::jsonb,
        '2026-12-05 14:22:40+05:30'
    ),
    (
        '88888888-8888-8888-8888-888888888803',
        '77777777-7777-7777-7777-777777777703',
        '11111111-1111-1111-1111-111111111102',
        'order_XYZmnop1234503',
        'pay_XYZmnop9988703',
        'hmac_sha256_verified_signature_sample_03',
        TRUE,
        350.00,
        'INR',
        'netbanking',
        'refunded',
        'RCPT-20261206-0002',
        '{"bank": "ICIC"}'::jsonb,
        '2026-12-06 08:10:00+05:30'
    );

INSERT INTO refunds (
    id, payment_id, booking_id, razorpay_refund_id, amount, currency,
    reason, status, gateway_payload, processed_at
)
VALUES
    (
        '99999999-9999-9999-9999-999999999901',
        '88888888-8888-8888-8888-888888888803',
        '77777777-7777-7777-7777-777777777703',
        'rfnd_XYZrefund0001',
        350.00,
        'INR',
        'Full refund for cancelled appointment BK-20261206-0002',
        'processed',
        '{"speed_processed": "normal", "batch_id": null}'::jsonb,
        '2026-12-06 09:20:00+05:30'
    );

-- ============================================================================
-- 8. Reviews (Completed Booking Only -> Trigger Updates Barbers Rating Stats)
-- ============================================================================

INSERT INTO reviews (
    id, booking_id, user_id, barber_id, rating, hairstyle_satisfaction_rating, comment, is_published
)
VALUES
    (
        'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1',
        '77777777-7777-7777-7777-777777777702',
        '11111111-1111-1111-1111-111111111103',
        '44444444-4444-4444-4444-444444444403',
        5,
        5,
        'Karthik nailed the Tapered Curly Fringe recommendation and the head massage was super relaxing.',
        TRUE
    );

COMMIT;
