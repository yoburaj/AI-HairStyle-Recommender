import { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { Calendar, Heart, Receipt, Star } from "lucide-react";
import axiosClient from "../api/axiosClient";
import { fetchFavorites } from "../store/aiSlice";
import { updateProfile } from "../store/authSlice";
import { fetchMyBookings } from "../store/bookingSlice";
import {
  getHairstyleImageUrl,
  handleHairstyleImageError,
} from "../utils/hairstyleImages";
import { extractErrorMessage } from "../utils/errorUtils";

export default function CustomerDashboardPage() {
  const dispatch = useDispatch();
  const { user } = useSelector((state) => state.auth);
  const { myBookings } = useSelector((state) => state.booking);
  const { favorites } = useSelector((state) => state.ai);

  const [myReviews, setMyReviews] = useState([]);
  const [reviewForm, setReviewForm] = useState({ bookingId: "", rating: 5, comment: "" });
  const [rescheduleForm, setRescheduleForm] = useState({ bookingId: "", newStart: "" });
  const [profileForm, setProfileForm] = useState({
    full_name: user?.full_name || "",
    phone: user?.phone || "",
    preferred_hair_type: user?.preferred_hair_type || "wavy",
  });
  const [receiptModal, setReceiptModal] = useState(null);
  const [cancelForm, setCancelForm] = useState({ bookingId: "", reason: "" });
  const [banner, setBanner] = useState("");
  const [errorBanner, setErrorBanner] = useState("");

  useEffect(() => {
    if (user) {
      setProfileForm({
        full_name: user.full_name || "",
        phone: user.phone || "",
        preferred_hair_type: user.preferred_hair_type || "wavy",
      });
    }
  }, [user]);

  const loadReviews = async () => {
    try {
      const { data } = await axiosClient.get("/reviews/my");
      setMyReviews(data);
    } catch {
      /* ignore */
    }
  };

  useEffect(() => {
    dispatch(fetchMyBookings());
    dispatch(fetchFavorites());
    loadReviews();
  }, [dispatch]);

  const handleCancel = async (e) => {
    e.preventDefault();
    if (!cancelForm.bookingId) return;
    setErrorBanner("");
    setBanner("");
    try {
      await axiosClient.post(`/bookings/${cancelForm.bookingId}/cancel`, {
        reason: cancelForm.reason.trim(),
      });
      setCancelForm({ bookingId: "", reason: "" });
      dispatch(fetchMyBookings());
      setBanner("Appointment cancelled.");
    } catch (err) {
      setErrorBanner(extractErrorMessage(err, "Failed to cancel appointment."));
    }
  };

  const handleReschedule = async (e) => {
    e.preventDefault();
    setErrorBanner("");
    setBanner("");
    try {
      await axiosClient.put(`/bookings/${rescheduleForm.bookingId}/reschedule`, {
        new_booking_start: new Date(rescheduleForm.newStart).toISOString(),
      });
      setRescheduleForm({ bookingId: "", newStart: "" });
      dispatch(fetchMyBookings());
      setBanner("Appointment rescheduled.");
    } catch (err) {
      setErrorBanner(extractErrorMessage(err, "Failed to reschedule appointment."));
    }
  };

  const handleSubmitReview = async (e) => {
    e.preventDefault();
    setErrorBanner("");
    setBanner("");
    try {
      await axiosClient.post("/reviews", {
        booking_id: reviewForm.bookingId,
        rating: Number(reviewForm.rating),
        hairstyle_satisfaction_rating: Number(reviewForm.rating),
        comment: reviewForm.comment,
      });
      setReviewForm({ bookingId: "", rating: 5, comment: "" });
      loadReviews();
      setBanner("Thank you! Your review has been published.");
    } catch (err) {
      setErrorBanner(extractErrorMessage(err, "Failed to submit review."));
    }
  };

  const handleViewReceipt = async (bookingId) => {
    setErrorBanner("");
    try {
      const { data } = await axiosClient.get(`/payments/receipt/${bookingId}`);
      setReceiptModal(data);
    } catch (err) {
      setErrorBanner(
        extractErrorMessage(err, "No captured payment receipt found for this booking.")
      );
    }
  };

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setErrorBanner("");
    setBanner("");
    const res = await dispatch(updateProfile(profileForm));
    if (updateProfile.fulfilled.match(res)) {
      setBanner("Profile updated.");
    } else {
      setErrorBanner(res.payload || "Failed to update profile.");
    }
  };

  return (
    <div className="mx-auto max-w-7xl space-y-8 px-4 py-10 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-gold-dark">
            Customer Portal
          </p>
          <h1 className="font-display text-3xl font-semibold text-obsidian">
            Welcome, {user?.full_name}
          </h1>
        </div>
      </div>

      {banner && (
        <div className="rounded-xl border border-gold bg-gold/10 px-4 py-3 text-sm font-medium text-obsidian">
          {banner}
        </div>
      )}
      {errorBanner && (
        <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700">
          {errorBanner}
        </div>
      )}

      <div className="grid gap-8 lg:grid-cols-12">
        {/* Appointments & History */}
        <div className="space-y-6 lg:col-span-8">
          <div className="card-luxury p-6">
            <h2 className="mb-4 flex items-center gap-2 font-display text-xl font-medium">
              <Calendar className="h-5 w-5 text-gold-dark" /> My Appointments
            </h2>

            <div className="space-y-4">
              {myBookings.length === 0 && (
                <p className="text-sm text-neutral-500">You have no bookings yet.</p>
              )}
              {myBookings.map((b) => (
                <div key={b.id} className="rounded-xl border border-neutral-200 p-4">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <span className="text-xs font-semibold text-gold-dark">
                        {b.booking_reference}
                      </span>
                      <h3 className="font-display text-lg font-medium">
                        {b.barber_name || "Assigned Barber"}
                        {b.hairstyle_name ? ` • ${b.hairstyle_name}` : ""}
                      </h3>
                      <p className="text-xs text-neutral-500">
                        {new Date(b.booking_start).toLocaleString()} ({b.total_duration_minutes} min)
                      </p>
                    </div>
                    <div className="text-right">
                      <span className="inline-block rounded-full bg-obsidian px-3 py-1 text-xs font-semibold uppercase text-gold">
                        {b.status}
                      </span>
                      <p className="mt-1 text-base font-bold text-obsidian">₹{b.total_amount}</p>
                    </div>
                  </div>

                  <div className="mt-3 flex flex-wrap gap-2 text-xs text-neutral-600">
                    {b.booking_services.map((s) => (
                      <span key={s.id} className="rounded bg-ivory px-2.5 py-1">
                        {s.service_name_snapshot} (₹{s.service_price})
                      </span>
                    ))}
                  </div>

                  <div className="mt-4 flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => handleViewReceipt(b.id)}
                      className="inline-flex items-center gap-1 rounded-lg border border-neutral-300 px-3 py-1.5 text-xs font-medium hover:border-gold"
                    >
                      <Receipt className="h-3.5 w-3.5" /> Receipt
                    </button>
                    {["pending", "confirmed"].includes(b.status) && (
                      <>
                        <button
                          type="button"
                          onClick={() =>
                            setRescheduleForm({ bookingId: b.id, newStart: "" })
                          }
                          className="rounded-lg border border-neutral-300 px-3 py-1.5 text-xs font-medium hover:border-gold"
                        >
                          Reschedule
                        </button>
                        <button
                          type="button"
                          onClick={() => setCancelForm({ bookingId: b.id, reason: "" })}
                          className="rounded-lg border border-red-200 px-3 py-1.5 text-xs font-medium text-red-600 hover:bg-red-50"
                        >
                          Cancel
                        </button>
                      </>
                    )}
                    {b.status === "completed" && (
                      <button
                        type="button"
                        onClick={() => setReviewForm({ ...reviewForm, bookingId: b.id })}
                        className="btn-gold px-3 py-1.5 text-xs"
                      >
                        <Star className="h-3.5 w-3.5" /> Leave Review
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {cancelForm.bookingId && (
            <form onSubmit={handleCancel} className="card-luxury space-y-3 p-5">
              <h3 className="font-display text-lg font-medium">Cancel Appointment</h3>
              <input
                type="text"
                required
                minLength={3}
                maxLength={500}
                placeholder="Reason for cancellation (min 3 characters)"
                value={cancelForm.reason}
                onChange={(e) => setCancelForm({ ...cancelForm, reason: e.target.value })}
                className="input-luxury"
              />
              <div className="flex gap-2">
                <button type="submit" className="btn-gold text-xs">
                  Confirm Cancellation
                </button>
                <button
                  type="button"
                  onClick={() => setCancelForm({ bookingId: "", reason: "" })}
                  className="btn-dark text-xs"
                >
                  Keep Appointment
                </button>
              </div>
            </form>
          )}

          {rescheduleForm.bookingId && (
            <form onSubmit={handleReschedule} className="card-luxury space-y-3 p-5">
              <h3 className="font-display text-lg font-medium">Reschedule Appointment</h3>
              <input
                type="datetime-local"
                required
                min={new Date(Date.now() - new Date().getTimezoneOffset() * 60000)
                  .toISOString()
                  .slice(0, 16)}
                value={rescheduleForm.newStart}
                onChange={(e) =>
                  setRescheduleForm({ ...rescheduleForm, newStart: e.target.value })
                }
                className="input-luxury max-w-sm"
              />
              <div className="flex gap-2">
                <button type="submit" className="btn-gold text-xs">
                  Confirm New Time
                </button>
                <button
                  type="button"
                  onClick={() => setRescheduleForm({ bookingId: "", newStart: "" })}
                  className="btn-dark text-xs"
                >
                  Cancel
                </button>
              </div>
            </form>
          )}

          {reviewForm.bookingId && (
            <form onSubmit={handleSubmitReview} className="card-luxury space-y-4 p-5">
              <h3 className="font-display text-lg font-medium">Rate Your Experience</h3>
              <select
                value={reviewForm.rating}
                onChange={(e) => setReviewForm({ ...reviewForm, rating: e.target.value })}
                className="input-luxury max-w-xs"
              >
                {[5, 4, 3, 2, 1].map((n) => (
                  <option key={n} value={n}>
                    {n} Stars
                  </option>
                ))}
              </select>
              <textarea
                rows={3}
                placeholder="Share feedback on your haircut & barber..."
                value={reviewForm.comment}
                onChange={(e) => setReviewForm({ ...reviewForm, comment: e.target.value })}
                className="input-luxury"
              />
              <button type="submit" className="btn-gold text-xs">
                Submit Review
              </button>
            </form>
          )}

          {/* Review History */}
          {myReviews.length > 0 && (
            <div className="card-luxury p-6">
              <h2 className="mb-3 font-display text-lg font-medium">My Reviews</h2>
              <div className="space-y-3">
                {myReviews.map((rev) => (
                  <div key={rev.id} className="rounded-lg border border-neutral-200 p-3 text-sm">
                    <div className="flex items-center justify-between">
                      <strong>{rev.barber_name}</strong>
                      <span className="font-semibold text-gold-dark">{rev.rating} / 5 ★</span>
                    </div>
                    <p className="mt-1 text-neutral-600">{rev.comment}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Profile & Saved Favourites */}
        <div className="space-y-6 lg:col-span-4">
          <form onSubmit={handleSaveProfile} className="card-luxury space-y-3 p-6">
            <h2 className="font-display text-lg font-medium">Profile Settings</h2>
            <input
              type="text"
              value={profileForm.full_name}
              onChange={(e) => setProfileForm({ ...profileForm, full_name: e.target.value })}
              className="input-luxury"
              placeholder="Full Name"
            />
            <input
              type="tel"
              value={profileForm.phone}
              onChange={(e) => setProfileForm({ ...profileForm, phone: e.target.value })}
              className="input-luxury"
              placeholder="Mobile Number"
            />
            <select
              value={profileForm.preferred_hair_type}
              onChange={(e) =>
                setProfileForm({ ...profileForm, preferred_hair_type: e.target.value })
              }
              className="input-luxury"
            >
              <option value="straight">Straight</option>
              <option value="wavy">Wavy</option>
              <option value="curly">Curly</option>
              <option value="coily">Coily</option>
            </select>
            <button type="submit" className="btn-dark w-full text-xs">
              Save Profile
            </button>
          </form>

          <div className="card-luxury p-6">
            <h2 className="mb-3 flex items-center gap-2 font-display text-lg font-medium">
              <Heart className="h-4 w-4 text-gold-dark" /> Saved Favourites
            </h2>
            <div className="space-y-3">
              {favorites.length === 0 && (
                <p className="text-xs text-neutral-500">No favourite hairstyles saved yet.</p>
              )}
              {favorites.map((fav) => (
                <div key={fav.id} className="flex items-center gap-3">
                  <img
                    src={getHairstyleImageUrl(fav.hairstyle)}
                    alt={fav.hairstyle.name}
                    onError={(e) => handleHairstyleImageError(e, fav.hairstyle)}
                    className="h-11 w-11 rounded-lg object-cover"
                  />
                  <div>
                    <p className="text-sm font-semibold">{fav.hairstyle.name}</p>
                    <p className="text-xs capitalize text-neutral-500">{fav.hairstyle.category}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {receiptModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-obsidian/70 p-4">
          <div className="card-luxury max-w-md w-full p-6">
            <h3 className="font-display text-xl font-medium">
              Payment Receipt • {receiptModal.receipt_number}
            </h3>
            <p className="mt-1 text-xs text-neutral-500">
              Order: {receiptModal.razorpay_order_id} | Payment: {receiptModal.razorpay_payment_id}
            </p>
            <div className="mt-4 space-y-2 border-y border-neutral-200 py-3 text-sm">
              {receiptModal.line_items.map((item, idx) => (
                <div key={idx} className="flex justify-between">
                  <span>{item.service_name}</span>
                  <span>₹{item.line_total}</span>
                </div>
              ))}
            </div>
            <div className="mt-3 flex justify-between font-bold">
              <span>Total Paid</span>
              <span className="text-gold-dark">₹{receiptModal.total_amount}</span>
            </div>
            <button
              type="button"
              onClick={() => setReceiptModal(null)}
              className="btn-dark mt-5 w-full text-xs"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
