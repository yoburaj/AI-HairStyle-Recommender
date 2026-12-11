import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";

const savedUser = (() => {
  try {
    return JSON.parse(localStorage.getItem("user") || "null");
  } catch {
    return null;
  }
})();

const DUMMY_TOKENS = {
  access_token: "dummy-access-token",
  refresh_token: "dummy-refresh-token",
};

const buildDummyUser = ({ role = "customer", identifier = "", payload = null } = {}) => {
  const isAdmin = role === "admin";
  const identifierValue = (identifier || "").trim();
  const payloadEmail = payload?.email?.trim();
  const email = payloadEmail || (identifierValue.includes("@") ? identifierValue : isAdmin ? "admin@dummy.trimora" : "customer@dummy.trimora");
  return {
    id: isAdmin ? "00000000-0000-0000-0000-000000000002" : "00000000-0000-0000-0000-000000000001",
    full_name: payload?.full_name?.trim() || (isAdmin ? "Dummy Admin" : "Dummy Customer"),
    email,
    phone: payload?.phone?.trim() || (!identifierValue.includes("@") ? identifierValue || null : null),
    role,
    gender: payload?.gender || null,
    avatar_url: null,
    preferred_hair_type: payload?.preferred_hair_type || "wavy",
    is_active: true,
    email_verified: true,
    last_login_at: new Date().toISOString(),
    created_at: new Date().toISOString(),
  };
};

export const registerUser = createAsyncThunk("auth/register", async (payload) => {
  return { ...DUMMY_TOKENS, user: buildDummyUser({ payload }) };
});

export const loginUser = createAsyncThunk("auth/login", async (payload) => {
  return {
    ...DUMMY_TOKENS,
    user: buildDummyUser({ role: payload?.role || "customer", identifier: payload?.identifier || "" }),
  };
});

export const fetchCurrentUser = createAsyncThunk("auth/me", async (_, { rejectWithValue }) => {
  try {
    const user = JSON.parse(localStorage.getItem("user") || "null");
    return user || rejectWithValue("No dummy user is signed in.");
  } catch {
    return rejectWithValue("Failed to load profile.");
  }
});

export const updateProfile = createAsyncThunk("auth/updateProfile", async (payload) => {
  const current = JSON.parse(localStorage.getItem("user") || "null") || {};
  return { ...current, ...payload };
});

const persistAuth = (data) => {
  localStorage.setItem("access_token", data.access_token);
  localStorage.setItem("refresh_token", data.refresh_token);
  localStorage.setItem("user", JSON.stringify(data.user));
};

const authSlice = createSlice({
  name: "auth",
  initialState: {
    user: savedUser,
    accessToken: localStorage.getItem("access_token"),
    loading: false,
    error: null,
  },
  reducers: {
    logout(state) {
      state.user = null;
      state.accessToken = null;
      state.error = null;
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      localStorage.removeItem("user");
    },
    clearAuthError(state) {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(registerUser.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(registerUser.fulfilled, (state, action) => {
        state.loading = false;
        state.user = action.payload.user;
        state.accessToken = action.payload.access_token;
        persistAuth(action.payload);
      })
      .addCase(registerUser.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(loginUser.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(loginUser.fulfilled, (state, action) => {
        state.loading = false;
        state.user = action.payload.user;
        state.accessToken = action.payload.access_token;
        persistAuth(action.payload);
      })
      .addCase(loginUser.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(fetchCurrentUser.fulfilled, (state, action) => {
        state.user = action.payload;
        localStorage.setItem("user", JSON.stringify(action.payload));
      })
      .addCase(updateProfile.fulfilled, (state, action) => {
        state.user = action.payload;
        localStorage.setItem("user", JSON.stringify(action.payload));
      });
  },
});

export const { logout, clearAuthError } = authSlice.actions;
export default authSlice.reducer;
