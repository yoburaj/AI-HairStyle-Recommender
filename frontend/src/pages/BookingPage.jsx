import { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { useNavigate } from "react-router-dom";
import { Calendar, CheckCircle2, Clock, CreditCard, Scissors, Star } from "lucide-react";
import axiosClient from "../api/axiosClient";
import {
  calculateQuote,
  fetchBarberSlots,
  fetchBarbers,
  fetchServices,
  resetBookingDraft,
  setSelectedBarber,
  toggleServiceSelection,
} from "../store/bookingSlice";
import {
  getHairstyleImageUrl,
  handleHairstyleImageError,
} from "../utils/hairstyleImages";
import { extractErrorMessage } from "../utils/errorUtils";

function getLocalTodayString() {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

export default function BookingPage() {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { user } = useSelector((state) => state.auth);
  const { selectedHairstyle, currentAnalysis } = useSelector((state) => state.ai);
  const { services, selectedServiceIds, quote, barbers, selectedBarber, slotsData, loadingSlots } =
    useSelector((state) => state.booking);

  const todayStr = getLocalTodayString();
  const [bookingDate, setBookingDate] = useState(todayStr);
  const [selectedSlot, setSelectedSlot] = useState(null);
  const [paymentMode, setPaymentMode] = useState("online");
  const [notes, setNotes] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [receipt, setReceipt] = useState(null);

  useEffect(() => {
    dispatch(fetchServices());
    dispatch(fetchBarbers());
  }, [dispatch]);

  useEffect(() => {
    dispatch(calculateQuote(selectedServiceIds));
  }, [dispatch, selectedServiceIds]);

  useEffect(() => {
    if (selectedBarber?.id && bookingDate) {
      const duration = Math.max(15, quote.total_duration_minutes || 30);
      dispatch(
        fetchBarberSlots({
          barberId: selectedBarber.id,
          bookingDate,
          durationMinutes: duration,
        })
      );
      setSelectedSlot(null);
    }
  }, [dispatch, selectedBarber?.id, bookingDate, quote.total_duration_minutes]);

  const handleConfirmAndPay = async () => {
    if (!user) {
      navigate("/login", { state: { from: { pathname: "/book" } } });
      return;
    }
    if (selectedServiceIds.length === 0 || !selectedBarber || !selectedSlot) {
      setError("Please select at least one service, a barber, and an available time slot.");
      return;
    }

    setSubmitting(true);
    setError("");

    try {
      // 1. Create booking record (pending if online, confirmed if pay_later)
      const { data: booking } = await axiosClient.post("/bookings", {
        barber_id: selectedBarber.id,
        service_ids: selectedServiceIds,
        booking_start: selectedSlot.start_time,
        hairstyle_id: selectedHairstyle?.id || null,
        face_analysis_id: currentAnalysis?.id || null,
        payment_mode: paymentMode,
        customer_notes: notes || null,
      });

      if (paymentMode === "pay_later") {
        dispatch(resetBookingDraft());
        navigate("/dashboard");
        return;
      }

      // 2. Create Razorpay Order on backend
      let order;
      try {
        const res = await axiosClient.post("/payments/create-order", {
          booking_id: booking.id,
        });
        order = res.data;
      } catch (orderErr) {
        try {
          await axiosClient.post(`/bookings/${booking.id}/cancel`, {
            reason: "Online payment initialization failed",
          });
        } catch {
          /* ignore cleanup failure */
        }
        const msg = extractErrorMessage(orderErr, "Unable to initialize online payment.");
        if (orderErr.response?.status === 503) {
          throw new Error(`${msg} Please choose 'Pay at Salon' to confirm your appointment.`);
        }
        throw new Error(msg);
      }

      if (!window.Razorpay) {
        throw new Error("Razorpay Checkout SDK did not load.");
      }

      // 3. Open Razorpay Checkout (UPI, Cards, NetBanking)
      const rzp = new window.Razorpay({
        key: order.razorpay_key_id,
        amount: order.amount_paise,
        currency: order.currency,
        name: "TRIMORA",
        description: `Appointment ${booking.booking_reference}`,
        order_id: order.razorpay_order_id,
        prefill: {
          name: order.customer_name,
          email: order.customer_email,
          contact: order.customer_phone || "",
        },
        theme: { color: "#D4AF37" },
        handler: async (response) => {
          try {
            await axiosClient.post("/payments/verify", {
              booking_id: booking.id,
              razorpay_order_id: response.razorpay_order_id,
              razorpay_payment_id: response.razorpay_payment_id,
              razorpay_signature: response.razorpay_signature,
            });
            const { data: rcpt } = await axiosClient.get(`/payments/receipt/${booking.id}`);
            setReceipt(rcpt);
            dispatch(resetBookingDraft());
          } catch (verifyErr) {
            setError(
              verifyErr.response?.data?.detail || "Payment signature verification failed on server."
            );
          } finally {
            setSubmitting(false);
          }
        },
        modal: {
          ondismiss: async () => {
            await axiosClient.post("/payments/failure", {
              razorpay_order_id: order.razorpay_order_id,
              failure_code: "CHECKOUT_DISMISSED",
              failure_reason: "Customer closed Razorpay checkout window.",
            });
            setSubmitting(false);
            setError("Payment was cancelled before completion. Booking remains pending.");
          },
        },
      });
      rzp.open();
    } catch (err) {
      setError(extractErrorMessage(err, "Failed to place booking."));
      setSubmitting(false);
    }
  };

  if (receipt) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-12">
        <div className="card-luxury p-8">
          <div className="flex items-center gap-3 text-emerald-700">
            <CheckCircle2 className="h-7 w-7" />
            <div>
              <h1 className="font-display text-2xl font-semibold text-obsidian">
                Appointment Confirmed
              </h1>
              <p className="text-xs text-neutral-500">Receipt #{receipt.receipt_number}</p>
            </div>
          </div>

          <div className="mt-6 space-y-2 border-y border-neutral-200 py-4 text-sm">
            <p>
              <strong>Booking Reference:</strong> {receipt.booking_reference}
            </p>
            <p>
              <strong>Barber:</strong> {receipt.barber_name}
            </p>
            {receipt.hairstyle_name && (
              <p>
                <strong>Selected Hairstyle:</strong> {receipt.hairstyle_name}
              </p>
            )}
            <p>
              <strong>Scheduled:</strong> {new Date(receipt.booking_start).toLocaleString()}
            </p>
            <p>
              <strong>Razorpay Payment ID:</strong> {receipt.razorpay_payment_id}
            </p>
          </div>

          <div className="mt-4 space-y-2">
            {receipt.line_items.map((item, idx) => (
              <div key={idx} className="flex justify-between text-sm">
                <span>
                  {item.service_name} ({item.duration_minutes} min)
                </span>
                <span className="font-semibold">₹{item.line_total}</span>
              </div>
            ))}
            <div className="flex justify-between border-t border-neutral-200 pt-3 text-base font-bold">
              <span>Total Paid</span>
              <span className="text-gold-dark">₹{receipt.total_amount}</span>
            </div>
          </div>

          <button onClick={() => navigate("/dashboard")} className="btn-gold mt-6 w-full">
            Go to My Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="mb-8">
        <h1 className="font-display text-3xl font-semibold text-obsidian">Book Your Appointment</h1>
      </div>

      <div className="grid gap-8 lg:grid-cols-12">
        {/* Left: Services, Barber, Date & Time */}
        <div className="space-y-8 lg:col-span-8">
          {/* Selected Hairstyle Banner */}
          {selectedHairstyle && (
            <div className="card-dark flex items-center justify-between gap-4 p-4">
              <div className="flex items-center gap-3">
                <img
                  src={getHairstyleImageUrl(selectedHairstyle)}
                  alt={selectedHairstyle.name}
                  onError={(e) => handleHairstyleImageError(e, selectedHairstyle)}
                  className="h-12 w-12 rounded-lg object-cover"
                />
                <div>
                  <p className="text-[11px] uppercase tracking-wider text-gold">
                    Selected Hairstyle
                  </p>
                  <p className="font-display text-base font-semibold">{selectedHairstyle.name}</p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => navigate("/styles")}
                className="btn-outline-gold px-3 py-1.5 text-xs"
              >
                Change
              </button>
            </div>
          )}

          {/* Step 1: Select Grooming Services */}
          <section className="card-luxury p-6">
            <h2 className="mb-4 flex items-center gap-2 font-display text-xl font-medium">
              <Scissors className="h-5 w-5 text-gold-dark" /> 1. Select Grooming Services
            </h2>
            <div className="grid gap-3 sm:grid-cols-2">
              {services.map((svc) => {
                const checked = selectedServiceIds.includes(svc.id);
                return (
                  <button
                    key={svc.id}
                    type="button"
                    onClick={() => dispatch(toggleServiceSelection(svc.id))}
                    className={`flex items-start justify-between rounded-xl border p-4 text-left transition ${
                      checked
                        ? "border-gold bg-gold/10 ring-1 ring-gold"
                        : "border-neutral-200 hover:border-gold/60"
                    }`}
                  >
                    <div>
                      <p className="font-semibold text-obsidian">{svc.name}</p>
                      <p className="mt-0.5 text-xs text-neutral-500">{svc.description}</p>
                      <p className="mt-2 inline-flex items-center gap-1 text-xs text-neutral-600">
                        <Clock className="h-3.5 w-3.5 text-gold-dark" /> {svc.duration_minutes} min
                      </p>
                    </div>
                    <span className="text-base font-bold text-obsidian">₹{svc.price}</span>
                  </button>
                );
              })}
            </div>
          </section>

          {/* Step 2: Select Barber */}
          <section className="card-luxury p-6">
            <h2 className="mb-4 font-display text-xl font-medium">2. Select Your Barber</h2>
            <div className="grid gap-4 sm:grid-cols-3">
              {barbers.map((barber) => {
                const active = selectedBarber?.id === barber.id;
                return (
                  <button
                    key={barber.id}
                    type="button"
                    onClick={() => dispatch(setSelectedBarber(barber))}
                    className={`rounded-xl border p-4 text-left transition ${
                      active
                        ? "border-gold bg-obsidian text-white ring-2 ring-gold"
                        : "border-neutral-200 bg-white hover:border-gold"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <p className="font-display text-base font-semibold">{barber.full_name}</p>
                      <span className="inline-flex items-center gap-1 text-xs font-semibold text-gold">
                        <Star className="h-3.5 w-3.5 fill-gold" /> {barber.average_rating}
                      </span>
                    </div>
                    <p className={`mt-1 text-xs ${active ? "text-neutral-300" : "text-neutral-500"}`}>
                      {barber.experience_years} yrs experience
                    </p>
                    <div className="mt-2 flex flex-wrap gap-1">
                      {barber.specializations.slice(0, 2).map((sp) => (
                        <span
                          key={sp}
                          className={`rounded px-2 py-0.5 text-[10px] ${
                            active ? "bg-gold/20 text-gold" : "bg-ivory text-neutral-700"
                          }`}
                        >
                          {sp}
                        </span>
                      ))}
                    </div>
                  </button>
                );
              })}
            </div>
          </section>

          {/* Step 3: Date & Available Time Slots */}
          <section className="card-luxury p-6">
            <h2 className="mb-4 flex items-center gap-2 font-display text-xl font-medium">
              <Calendar className="h-5 w-5 text-gold-dark" /> 3. Select Date & Available Slot
            </h2>
            <div className="mb-4 max-w-xs">
              <input
                type="date"
                min={todayStr}
                value={bookingDate}
                onChange={(e) => setBookingDate(e.target.value)}
                className="input-luxury"
              />
            </div>

            {!selectedBarber ? (
              <p className="text-sm text-neutral-500">Select a barber above to view available slots.</p>
            ) : loadingSlots ? (
              <p className="text-sm text-neutral-500">Checking live barber availability...</p>
            ) : slotsData?.slots?.length === 0 ? (
              <p className="text-sm text-neutral-500">
                No working shifts available on this date. Please choose another date.
              </p>
            ) : (
              <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3 md:grid-cols-4">
                {slotsData?.slots?.map((slot) => {
                  const chosen = selectedSlot?.start_time === slot.start_time;
                  return (
                    <button
                      key={slot.start_time}
                      type="button"
                      disabled={!slot.is_available}
                      onClick={() => setSelectedSlot(slot)}
                      className={`rounded-lg border px-3 py-2 text-xs font-medium transition ${
                        !slot.is_available
                          ? "cursor-not-allowed border-neutral-200 bg-neutral-100 text-neutral-400 line-through"
                          : chosen
                          ? "border-gold bg-obsidian text-gold"
                          : "border-neutral-300 bg-white text-obsidian hover:border-gold"
                      }`}
                    >
                      {slot.display_label}
                    </button>
                  );
                })}
              </div>
            )}
          </section>
        </div>

        {/* Right: Booking & Payment Summary */}
        <aside className="lg:col-span-4">
          <div className="card-dark sticky top-24 space-y-5 p-6">
            <h2 className="font-display text-xl font-medium text-gold">Booking Summary</h2>

            <div className="space-y-2 border-b border-neutral-800 pb-4 text-sm">
              {quote.items.length === 0 ? (
                <p className="text-neutral-400">No grooming services selected yet.</p>
              ) : (
                quote.items.map((item) => (
                  <div key={item.service_id} className="flex justify-between">
                    <span className="text-neutral-300">
                      {item.name} ({item.duration_minutes}m)
                    </span>
                    <span className="font-semibold text-white">₹{item.line_total}</span>
                  </div>
                ))
              )}
            </div>

            <div className="space-y-1.5 text-sm">
              <div className="flex justify-between text-neutral-400">
                <span>Estimated Duration</span>
                <span>{quote.total_duration_minutes} mins</span>
              </div>
              <div className="flex justify-between text-lg font-bold text-white">
                <span>Total Amount</span>
                <span className="text-gold">₹{quote.subtotal_amount}</span>
              </div>
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold uppercase text-neutral-400">
                Payment Method
              </label>
              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={() => setPaymentMode("online")}
                  className={`rounded-lg border px-3 py-2 text-xs font-semibold ${
                    paymentMode === "online"
                      ? "border-gold bg-gold text-obsidian"
                      : "border-neutral-700 text-neutral-300"
                  }`}
                >
                  Razorpay Online
                </button>
                <button
                  type="button"
                  onClick={() => setPaymentMode("pay_later")}
                  className={`rounded-lg border px-3 py-2 text-xs font-semibold ${
                    paymentMode === "pay_later"
                      ? "border-gold bg-gold text-obsidian"
                      : "border-neutral-700 text-neutral-300"
                  }`}
                >
                  Pay at Salon
                </button>
              </div>
            </div>

            <textarea
              rows={2}
              placeholder="Optional styling instructions for your barber..."
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              className="w-full rounded-lg border border-neutral-700 bg-obsidian px-3 py-2 text-xs text-white outline-none focus:border-gold"
            />

            {error && (
              <div className="rounded-lg border border-red-500/40 bg-red-950/60 p-3 text-xs text-red-200">
                {error}
              </div>
            )}

            <button
              type="button"
              disabled={submitting || selectedServiceIds.length === 0 || !selectedBarber || !selectedSlot}
              onClick={handleConfirmAndPay}
              className="btn-gold w-full"
            >
              <CreditCard className="h-4 w-4" />
              {submitting
                ? "Processing..."
                : paymentMode === "online"
                ? `Pay ₹${quote.subtotal_amount} & Confirm`
                : "Confirm Pay-Later Booking"}
            </button>
          </div>
        </aside>
      </div>
    </div>
  );
}
