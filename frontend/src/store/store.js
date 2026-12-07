import { configureStore } from "@reduxjs/toolkit";
import authReducer from "./authSlice";
import aiReducer from "./aiSlice";
import bookingReducer from "./bookingSlice";

export const store = configureStore({
  reducer: {
    auth: authReducer,
    ai: aiReducer,
    booking: bookingReducer,
  },
});
