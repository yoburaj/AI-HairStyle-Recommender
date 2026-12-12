import { useEffect, useState } from "react";
import { BarChart3, Calendar, CreditCard, Scissors, Sparkles, Users } from "lucide-react";
import axiosClient from "../api/axiosClient";
import { extractErrorMessage } from "../utils/errorUtils";

const TABS = [
  { key: "reports", label: "Reports", icon: BarChart3 },
  { key: "services", label: "Services & Pricing", icon: Scissors },
  { key: "barbers", label: "Barbers", icon: Users },
  { key: "hairstyles", label: "Catalogue & AI", icon: Sparkles },
  { key: "appointments", label: "Appointments", icon: Calendar },
  { key: "payments", label: "Payments & Refunds", icon: CreditCard },
  { key: "users", label: "Users", icon: Users },
];

const EMPTY_BARBER_FORM = {
  full_name: "",
  email: "",
  phone: "",
  experience_years: "3",
  specializations: "",
  bio: "",
  profile_image_url: "",
  is_active: true,
};

export default function AdminDashboardPage() {
  const [tab, setTab] = useState("reports");
  const [report, setReport] = useState(null);
  const [services, setServices] = useState([]);
  const [barbers, setBarbers] = useState([]);
  const [hairstyles, setHairstyles] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [payments, setPayments] = useState([]);
  const [users, setUsers] = useState([]);
  const [newService, setNewService] = useState({
    name: "",
    description: "",
    price: "250",
    duration_minutes: "30",
    category: "grooming",
  });
  const [barberForm, setBarberForm] = useState(EMPTY_BARBER_FORM);
  const [editingBarberId, setEditingBarberId] = useState(null);
  const [barberError, setBarberError] = useState("");
  const [barberStatusMsg, setBarberStatusMsg] = useState("");
  const [savingBarber, setSavingBarber] = useState(false);
  const [dashboardError, setDashboardError] = useState("");

  const loadAll = async () => {
    setDashboardError("");
    try {
      const [rep, svc, brb, sty, apt, pay, usr] = await Promise.all([
        axiosClient.get("/admin/reports/overview"),
        axiosClient.get("/admin/services"),
        axiosClient.get("/admin/barbers"),
        axiosClient.get("/admin/hairstyles"),
        axiosClient.get("/admin/appointments"),
        axiosClient.get("/admin/payments"),
        axiosClient.get("/admin/users"),
      ]);
      setReport(rep.data);
      setServices(svc.data);
      setBarbers(brb.data);
      setHairstyles(sty.data);
      setAppointments(apt.data);
      setPayments(pay.data);
      setUsers(usr.data);
    } catch (err) {
      setDashboardError(extractErrorMessage(err, "Failed to load admin dashboard data."));
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleCreateService = async (e) => {
    e.preventDefault();
    setDashboardError("");
    try {
      await axiosClient.post("/admin/services", {
        ...newService,
        price: Number(newService.price),
        duration_minutes: Number(newService.duration_minutes),
      });
      setNewService({
        name: "",
        description: "",
        price: "250",
        duration_minutes: "30",
        category: "grooming",
      });
      await loadAll();
    } catch (err) {
      setDashboardError(extractErrorMessage(err, "Failed to add service."));
    }
  };

  const handleUpdatePrice = async (svc) => {
    const nextPrice = prompt(`Update price (INR) for ${svc.name}:`, String(svc.price));
    if (nextPrice === null) return;
    const parsed = Number(nextPrice);
    if (!Number.isFinite(parsed) || parsed < 0) {
      setDashboardError("Please enter a valid non-negative numeric price.");
      return;
    }
    setDashboardError("");
    try {
      await axiosClient.put(`/admin/services/${svc.id}`, { price: parsed });
      await loadAll();
    } catch (err) {
      setDashboardError(extractErrorMessage(err, "Failed to update service price."));
    }
  };

  const handleToggleService = async (svc) => {
    setDashboardError("");
    try {
      await axiosClient.put(`/admin/services/${svc.id}`, { is_active: !svc.is_active });
      await loadAll();
    } catch (err) {
      setDashboardError(extractErrorMessage(err, "Failed to update service status."));
    }
  };

  const handleStartEditBarber = (barber) => {
    setEditingBarberId(barber.id);
    setBarberError("");
    setBarberStatusMsg("");
    setBarberForm({
      full_name: barber.full_name || "",
      email: barber.email || "",
      phone: barber.phone || "",
      experience_years: String(barber.experience_years ?? 0),
      specializations: (barber.specializations || []).join(", "),
      bio: barber.bio || "",
      profile_image_url: barber.profile_image_url || "",
      is_active: Boolean(barber.is_active),
    });
  };

  const handleCancelEditBarber = () => {
    setEditingBarberId(null);
    setBarberForm(EMPTY_BARBER_FORM);
    setBarberError("");
  };

  const handleSubmitBarber = async (e) => {
    e.preventDefault();
    setBarberError("");
    setBarberStatusMsg("");
    setSavingBarber(true);
    const payload = {
      full_name: barberForm.full_name.trim(),
      email: barberForm.email.trim() || null,
      phone: barberForm.phone.trim(),
      experience_years: Number(barberForm.experience_years),
      specializations: barberForm.specializations
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
      bio: barberForm.bio.trim() || null,
      profile_image_url: barberForm.profile_image_url.trim() || null,
      is_active: barberForm.is_active,
    };

    try {
      if (editingBarberId) {
        await axiosClient.put(`/admin/barbers/${editingBarberId}`, payload);
        setBarberStatusMsg("Barber updated successfully.");
      } else {
        await axiosClient.post("/admin/barbers", payload);
        setBarberStatusMsg("Barber added successfully (default Tue–Sun 10:00–20:00 schedule created).");
      }
      setEditingBarberId(null);
      setBarberForm(EMPTY_BARBER_FORM);
      await loadAll();
    } catch (err) {
      setBarberError(extractErrorMessage(err, "Failed to save barber."));
    } finally {
      setSavingBarber(false);
    }
  };

  const handleToggleBarber = async (barber) => {
    setBarberError("");
    setBarberStatusMsg("");
    try {
      await axiosClient.put(`/admin/barbers/${barber.id}`, { is_active: !barber.is_active });
      await loadAll();
    } catch (err) {
      setBarberError(extractErrorMessage(err, "Failed to update barber status."));
    }
  };

  const handleBookingStatus = async (bookingId, status) => {
    setDashboardError("");
    try {
      await axiosClient.patch(`/admin/appointments/${bookingId}/status`, { status });
      await loadAll();
    } catch (err) {
      setDashboardError(extractErrorMessage(err, "Failed to update booking status."));
    }
  };

  const handleToggleUser = async (user) => {
    setDashboardError("");
    try {
      await axiosClient.patch(`/admin/users/${user.id}`, { is_active: !user.is_active });
      await loadAll();
    } catch (err) {
      setDashboardError(extractErrorMessage(err, "Failed to update user status."));
    }
  };

  const handleRefund = async (paymentId) => {
    const reason = prompt("Refund reason (min 3 characters):");
    if (!reason || reason.trim().length < 3) return;
    setDashboardError("");
    try {
      await axiosClient.post(`/payments/${paymentId}/refund`, { reason: reason.trim() });
      await loadAll();
    } catch (err) {
      setDashboardError(extractErrorMessage(err, "Failed to issue refund."));
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="mb-6">
        
        <h1 className="font-display text-3xl font-semibold text-obsidian">Admin Dashboard</h1>
      </div>

      <div className="mb-8 flex flex-wrap gap-2">
        {TABS.map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.key}
              type="button"
              onClick={() => setTab(t.key)}
              className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold transition ${
                tab === t.key
                  ? "bg-obsidian text-gold"
                  : "border border-neutral-200 bg-white text-neutral-700 hover:border-gold"
              }`}
            >
              <Icon className="h-4 w-4" />
              {t.label}
            </button>
          );
        })}
      </div>

      {dashboardError && (
        <div className="mb-6 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700">
          {dashboardError}
        </div>
      )}

      {tab === "reports" && report && (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              ["Total Revenue", `₹${report.total_revenue_inr}`],
              ["Total Bookings", report.total_bookings],
              ["AI Face Scans", report.total_face_analyses],
              ["Active Customers", report.total_users],
            ].map(([label, val]) => (
              <div key={label} className="card-dark p-5">
                <p className="text-xs uppercase tracking-wider text-neutral-400">{label}</p>
                <p className="mt-2 font-display text-3xl font-semibold text-gold">{val}</p>
              </div>
            ))}
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="card-luxury p-6">
              <h3 className="font-display text-lg font-medium">Top Grooming Services</h3>
              <div className="mt-4 space-y-2 text-sm">
                {report.top_services.map((s) => (
                  <div key={s.name} className="flex justify-between border-b border-neutral-100 pb-2">
                    <span>{s.name}</span>
                    <span className="font-semibold">
                      {s.bookings_count} bookings • ₹{s.revenue_inr}
                    </span>
                  </div>
                ))}
              </div>
            </div>
            <div className="card-luxury p-6">
              <h3 className="font-display text-lg font-medium">Detected Face Shape Insights</h3>
              <div className="mt-4 space-y-2 text-sm">
                {Object.entries(report.face_shape_distribution).map(([shape, count]) => (
                  <div key={shape} className="flex justify-between border-b border-neutral-100 pb-2">
                    <span className="capitalize">{shape}</span>
                    <span className="font-semibold">{count} scans</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {tab === "services" && (
        <div className="grid gap-6 lg:grid-cols-12">
          <form onSubmit={handleCreateService} className="card-luxury space-y-3 p-6 lg:col-span-4">
            <h3 className="font-display text-lg font-medium">Add Grooming Service</h3>
            <input
              type="text"
              required
              placeholder="Service name"
              value={newService.name}
              onChange={(e) => setNewService({ ...newService, name: e.target.value })}
              className="input-luxury"
            />
            <input
              type="text"
              required
              placeholder="Description"
              value={newService.description}
              onChange={(e) => setNewService({ ...newService, description: e.target.value })}
              className="input-luxury"
            />
            <div className="grid grid-cols-2 gap-3">
              <input
                type="number"
                required
                placeholder="Price (INR)"
                value={newService.price}
                onChange={(e) => setNewService({ ...newService, price: e.target.value })}
                className="input-luxury"
              />
              <input
                type="number"
                required
                placeholder="Minutes"
                value={newService.duration_minutes}
                onChange={(e) =>
                  setNewService({ ...newService, duration_minutes: e.target.value })
                }
                className="input-luxury"
              />
            </div>
            <button type="submit" className="btn-gold w-full text-xs">
              Add Service
            </button>
          </form>

          <div className="card-luxury overflow-x-auto p-6 lg:col-span-8">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-neutral-200 text-xs uppercase text-neutral-500">
                  <th className="py-2">Service</th>
                  <th>Price</th>
                  <th>Duration</th>
                  <th>Status</th>
                  <th className="text-right">Actions</th>
                </tr>
              </thead>
              <tbody>
                {services.map((svc) => (
                  <tr key={svc.id} className="border-b border-neutral-100">
                    <td className="py-3 font-medium">{svc.name}</td>
                    <td>₹{svc.price}</td>
                    <td>{svc.duration_minutes} min</td>
                    <td>{svc.is_active ? "Active" : "Inactive"}</td>
                    <td className="space-x-2 text-right">
                      <button
                        type="button"
                        onClick={() => handleUpdatePrice(svc)}
                        className="text-xs font-semibold text-gold-dark underline"
                      >
                        Edit Price
                      </button>
                      <button
                        type="button"
                        onClick={() => handleToggleService(svc)}
                        className="text-xs font-semibold text-obsidian underline"
                      >
                        {svc.is_active ? "Deactivate" : "Activate"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === "barbers" && (
        <div className="grid gap-6 lg:grid-cols-12">
          <form onSubmit={handleSubmitBarber} className="card-luxury space-y-3 p-6 lg:col-span-4">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-lg font-medium">
                {editingBarberId ? "Edit Barber" : "Add Barber"}
              </h3>
              {editingBarberId && (
                <button
                  type="button"
                  onClick={handleCancelEditBarber}
                  className="text-xs font-semibold text-neutral-500 underline hover:text-obsidian"
                >
                  Cancel
                </button>
              )}
            </div>

            {barberError && (
              <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">
                {barberError}
              </div>
            )}
            {barberStatusMsg && (
              <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs text-emerald-700">
                {barberStatusMsg}
              </div>
            )}

            <div>
              <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                Full Name
              </label>
              <input
                type="text"
                required
                minLength={2}
                placeholder="e.g. Rohan Verma"
                value={barberForm.full_name}
                onChange={(e) => setBarberForm({ ...barberForm, full_name: e.target.value })}
                className="input-luxury"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                  Phone
                </label>
                <input
                  type="tel"
                  required
                  minLength={8}
                  maxLength={20}
                  placeholder="Enter phone number"
                  value={barberForm.phone}
                  onChange={(e) => setBarberForm({ ...barberForm, phone: e.target.value })}
                  className="input-luxury"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                  Experience (yrs)
                </label>
                <input
                  type="number"
                  required
                  min={0}
                  max={60}
                  value={barberForm.experience_years}
                  onChange={(e) =>
                    setBarberForm({ ...barberForm, experience_years: e.target.value })
                  }
                  className="input-luxury"
                />
              </div>
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                Email (optional)
              </label>
              <input
                type="email"
                placeholder="Enter email address"
                value={barberForm.email}
                onChange={(e) => setBarberForm({ ...barberForm, email: e.target.value })}
                className="input-luxury"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                Specializations (comma separated)
              </label>
              <input
                type="text"
                placeholder="Fade Haircuts, Beard Styling"
                value={barberForm.specializations}
                onChange={(e) => setBarberForm({ ...barberForm, specializations: e.target.value })}
                className="input-luxury"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                Bio (optional)
              </label>
              <textarea
                rows={2}
                placeholder="Short stylist bio..."
                value={barberForm.bio}
                onChange={(e) => setBarberForm({ ...barberForm, bio: e.target.value })}
                className="input-luxury"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
                Profile Image URL (optional)
              </label>
              <input
                type="url"
                placeholder="https://..."
                value={barberForm.profile_image_url}
                onChange={(e) =>
                  setBarberForm({ ...barberForm, profile_image_url: e.target.value })
                }
                className="input-luxury"
              />
            </div>

            <label className="flex items-center gap-2 text-xs font-medium text-neutral-700">
              <input
                type="checkbox"
                checked={barberForm.is_active}
                onChange={(e) => setBarberForm({ ...barberForm, is_active: e.target.checked })}
                className="accent-gold"
              />
              Active for customer bookings
            </label>

            <button type="submit" disabled={savingBarber} className="btn-gold w-full text-xs">
              {savingBarber
                ? "Saving..."
                : editingBarberId
                ? "Save Barber Changes"
                : "Add Barber"}
            </button>
          </form>

          <div className="card-luxury p-6 lg:col-span-8">
            <h3 className="mb-4 font-display text-lg font-medium">
              Individual Barbers ({barbers.length})
            </h3>
            <div className="grid gap-4 sm:grid-cols-2">
              {barbers.map((b) => (
                <div
                  key={b.id}
                  className={`flex flex-col justify-between rounded-xl border p-4 ${
                    editingBarberId === b.id
                      ? "border-gold bg-gold/5 ring-1 ring-gold"
                      : "border-neutral-200"
                  }`}
                >
                  <div>
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <p className="font-display text-base font-medium text-obsidian">
                          {b.full_name}
                        </p>
                        <p className="text-xs text-neutral-500">
                          {b.experience_years} yrs • {b.average_rating} ★ ({b.total_reviews} reviews)
                        </p>
                      </div>
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                          b.is_active
                            ? "bg-emerald-50 text-emerald-700"
                            : "bg-neutral-100 text-neutral-500"
                        }`}
                      >
                        {b.is_active ? "Active" : "Inactive"}
                      </span>
                    </div>

                    <p className="mt-2 text-xs text-neutral-600">
                      {b.phone}
                      {b.email ? ` • ${b.email}` : ""}
                    </p>
                    {b.specializations?.length > 0 && (
                      <p className="mt-1.5 text-xs text-neutral-600">
                        {b.specializations.join(", ")}
                      </p>
                    )}
                    {b.bio && <p className="mt-1.5 text-xs text-neutral-500">{b.bio}</p>}
                  </div>

                  <div className="mt-4 flex items-center gap-3 border-t border-neutral-100 pt-3">
                    <button
                      type="button"
                      onClick={() => handleStartEditBarber(b)}
                      className="text-xs font-semibold text-gold-dark underline"
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      onClick={() => handleToggleBarber(b)}
                      className="text-xs font-semibold text-obsidian underline"
                    >
                      {b.is_active ? "Deactivate" : "Activate"}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {tab === "hairstyles" && (
        <div className="card-luxury p-6">
          <h3 className="mb-4 font-display text-lg font-medium">
            Hairstyle Catalogue ({hairstyles.length})
          </h3>
          <div className="grid gap-4 sm:grid-cols-3">
            {hairstyles.map((h) => (
              <div key={h.id} className="rounded-xl border border-neutral-200 p-4">
                <p className="font-semibold">{h.name}</p>
                <p className="text-xs capitalize text-neutral-500">
                  {h.category} • {h.hair_length}
                </p>
                <p className="mt-1 text-xs text-neutral-600">
                  Shapes: {h.suitable_face_shapes.join(", ")}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === "appointments" && (
        <div className="card-luxury overflow-x-auto p-6">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-neutral-200 text-xs uppercase text-neutral-500">
                <th className="py-2">Reference</th>
                <th>Barber</th>
                <th>Scheduled</th>
                <th>Total</th>
                <th>Status</th>
                <th className="text-right">Update Status</th>
              </tr>
            </thead>
            <tbody>
              {appointments.map((apt) => (
                <tr key={apt.id} className="border-b border-neutral-100">
                  <td className="py-3 font-semibold">{apt.booking_reference}</td>
                  <td>{apt.barber_name}</td>
                  <td>{new Date(apt.booking_start).toLocaleString()}</td>
                  <td>₹{apt.total_amount}</td>
                  <td className="capitalize">{apt.status}</td>
                  <td className="text-right">
                    <select
                      value={apt.status}
                      onChange={(e) => handleBookingStatus(apt.id, e.target.value)}
                      className="rounded border border-neutral-300 px-2 py-1 text-xs"
                    >
                      {["pending", "confirmed", "in_progress", "completed", "cancelled", "no_show"].map(
                        (st) => (
                          <option key={st} value={st}>
                            {st}
                          </option>
                        )
                      )}
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "payments" && (
        <div className="card-luxury overflow-x-auto p-6">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-neutral-200 text-xs uppercase text-neutral-500">
                <th className="py-2">Receipt</th>
                <th>Order ID</th>
                <th>Method</th>
                <th>Amount</th>
                <th>Status</th>
                <th className="text-right">Action</th>
              </tr>
            </thead>
            <tbody>
              {payments.map((p) => (
                <tr key={p.id} className="border-b border-neutral-100">
                  <td className="py-3 font-medium">{p.receipt_number}</td>
                  <td className="font-mono text-xs">{p.razorpay_order_id}</td>
                  <td className="uppercase">{p.payment_method || "-"}</td>
                  <td>₹{p.amount}</td>
                  <td className="capitalize">{p.status}</td>
                  <td className="text-right">
                    {p.status === "captured" && (
                      <button
                        type="button"
                        onClick={() => handleRefund(p.id)}
                        className="text-xs font-semibold text-red-600 underline"
                      >
                        Issue Refund
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "users" && (
        <div className="card-luxury overflow-x-auto p-6">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-neutral-200 text-xs uppercase text-neutral-500">
                <th className="py-2">Name</th>
                <th>Email</th>
                <th>Role</th>
                <th>Status</th>
                <th className="text-right">Action</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id} className="border-b border-neutral-100">
                  <td className="py-3 font-medium">{u.full_name}</td>
                  <td>{u.email}</td>
                  <td className="capitalize">{u.role}</td>
                  <td>{u.is_active ? "Active" : "Suspended"}</td>
                  <td className="text-right">
                    <button
                      type="button"
                      onClick={() => handleToggleUser(u)}
                      className="text-xs font-semibold text-gold-dark underline"
                    >
                      {u.is_active ? "Suspend" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
