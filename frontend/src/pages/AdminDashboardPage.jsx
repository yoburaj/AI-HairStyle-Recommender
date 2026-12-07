import { useEffect, useState } from "react";
import { BarChart3, Calendar, CreditCard, Scissors, Sparkles, Users } from "lucide-react";
import axiosClient from "../api/axiosClient";

const TABS = [
  { key: "reports", label: "Reports", icon: BarChart3 },
  { key: "services", label: "Services & Pricing", icon: Scissors },
  { key: "barbers", label: "Barbers", icon: Users },
  { key: "hairstyles", label: "Catalogue & AI", icon: Sparkles },
  { key: "appointments", label: "Appointments", icon: Calendar },
  { key: "payments", label: "Payments & Refunds", icon: CreditCard },
  { key: "users", label: "Users", icon: Users },
];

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

  const loadAll = async () => {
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
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleCreateService = async (e) => {
    e.preventDefault();
    await axiosClient.post("/admin/services", {
      ...newService,
      price: Number(newService.price),
      duration_minutes: Number(newService.duration_minutes),
    });
    setNewService({ name: "", description: "", price: "250", duration_minutes: "30", category: "grooming" });
    loadAll();
  };

  const handleUpdatePrice = async (svc) => {
    const nextPrice = prompt(`Update price (INR) for ${svc.name}:`, String(svc.price));
    if (!nextPrice) return;
    await axiosClient.put(`/admin/services/${svc.id}`, { price: Number(nextPrice) });
    loadAll();
  };

  const handleToggleService = async (svc) => {
    await axiosClient.put(`/admin/services/${svc.id}`, { is_active: !svc.is_active });
    loadAll();
  };

  const handleBookingStatus = async (bookingId, status) => {
    await axiosClient.patch(`/admin/appointments/${bookingId}/status`, { status });
    loadAll();
  };

  const handleToggleUser = async (user) => {
    await axiosClient.patch(`/admin/users/${user.id}`, { is_active: !user.is_active });
    loadAll();
  };

  const handleRefund = async (paymentId) => {
    const reason = prompt("Refund reason:");
    if (!reason) return;
    await axiosClient.post(`/payments/${paymentId}/refund`, { reason });
    loadAll();
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="mb-6">
        <p className="text-xs font-semibold uppercase tracking-widest text-gold-dark">
          Module 10 • Studio Operations Console
        </p>
        <h1 className="font-display text-3xl font-bold text-obsidian">Admin Dashboard</h1>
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
                <p className="mt-2 font-display text-3xl font-bold text-gold">{val}</p>
              </div>
            ))}
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="card-luxury p-6">
              <h3 className="font-display text-lg font-semibold">Top Grooming Services</h3>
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
              <h3 className="font-display text-lg font-semibold">Detected Face Shape Insights</h3>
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
            <h3 className="font-display text-lg font-semibold">Add Grooming Service</h3>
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
        <div className="card-luxury p-6">
          <h3 className="mb-4 font-display text-lg font-semibold">Individual Barbers</h3>
          <div className="grid gap-4 sm:grid-cols-3">
            {barbers.map((b) => (
              <div key={b.id} className="rounded-xl border border-neutral-200 p-4">
                <p className="font-display text-base font-semibold">{b.full_name}</p>
                <p className="text-xs text-neutral-500">
                  {b.experience_years} yrs • {b.average_rating} ★ ({b.total_reviews} reviews)
                </p>
                <p className="mt-2 text-xs text-neutral-600">{b.specializations.join(", ")}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === "hairstyles" && (
        <div className="card-luxury p-6">
          <h3 className="mb-4 font-display text-lg font-semibold">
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
