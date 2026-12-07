import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import axiosClient from "../api/axiosClient";

export const fetchServices = createAsyncThunk("booking/services", async () => {
  const { data } = await axiosClient.get("/services");
  return data;
});

export const calculateQuote = createAsyncThunk("booking/quote", async (serviceIds) => {
  if (!serviceIds || serviceIds.length === 0) {
    return { items: [], subtotal_amount: "0.00", total_duration_minutes: 0, currency: "INR" };
  }
  const { data } = await axiosClient.post("/services/calculate-quote", { service_ids: serviceIds });
  return data;
});

export const fetchBarbers = createAsyncThunk("booking/barbers", async () => {
  const { data } = await axiosClient.get("/barbers");
  return data;
});

export const fetchBarberSlots = createAsyncThunk(
  "booking/slots",
  async ({ barberId, bookingDate, durationMinutes }) => {
    const { data } = await axiosClient.get(`/barbers/${barberId}/slots`, {
      params: { booking_date: bookingDate, duration_minutes: durationMinutes },
    });
    return data;
  }
);

export const fetchMyBookings = createAsyncThunk("booking/myBookings", async () => {
  const { data } = await axiosClient.get("/bookings/my");
  return data;
});

const bookingSlice = createSlice({
  name: "booking",
  initialState: {
    services: [],
    selectedServiceIds: [],
    quote: { items: [], subtotal_amount: "0.00", total_duration_minutes: 0, currency: "INR" },
    barbers: [],
    selectedBarber: null,
    slotsData: null,
    myBookings: [],
    loadingSlots: false,
  },
  reducers: {
    toggleServiceSelection(state, action) {
      const id = action.payload;
      if (state.selectedServiceIds.includes(id)) {
        state.selectedServiceIds = state.selectedServiceIds.filter((s) => s !== id);
      } else {
        state.selectedServiceIds.push(id);
      }
    },
    setSelectedBarber(state, action) {
      state.selectedBarber = action.payload;
    },
    resetBookingDraft(state) {
      state.selectedServiceIds = [];
      state.quote = { items: [], subtotal_amount: "0.00", total_duration_minutes: 0, currency: "INR" };
      state.selectedBarber = null;
      state.slotsData = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchServices.fulfilled, (state, action) => {
        state.services = action.payload;
      })
      .addCase(calculateQuote.fulfilled, (state, action) => {
        state.quote = action.payload;
      })
      .addCase(fetchBarbers.fulfilled, (state, action) => {
        state.barbers = action.payload;
      })
      .addCase(fetchBarberSlots.pending, (state) => {
        state.loadingSlots = true;
      })
      .addCase(fetchBarberSlots.fulfilled, (state, action) => {
        state.loadingSlots = false;
        state.slotsData = action.payload;
      })
      .addCase(fetchBarberSlots.rejected, (state) => {
        state.loadingSlots = false;
      })
      .addCase(fetchMyBookings.fulfilled, (state, action) => {
        state.myBookings = action.payload;
      });
  },
});

export const { toggleServiceSelection, setSelectedBarber, resetBookingDraft } = bookingSlice.actions;
export default bookingSlice.reducer;
