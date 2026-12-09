import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import axiosClient from "../api/axiosClient";
import { extractErrorMessage } from "../utils/errorUtils";

export const analyzeFacePhoto = createAsyncThunk(
  "ai/analyzeFacePhoto",
  async ({ file, consentGiven, declaredHairType }, { rejectWithValue }) => {
    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("consent_given", String(consentGiven));
      if (declaredHairType) {
        formData.append("declared_hair_type", declaredHairType);
      }
      const { data } = await axiosClient.post("/face-analysis/analyze", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      return data;
    } catch (err) {
      return rejectWithValue(extractErrorMessage(err, "AI face analysis failed."));
    }
  }
);

export const fetchAnalysisHistory = createAsyncThunk("ai/history", async (_, { rejectWithValue }) => {
  try {
    const { data } = await axiosClient.get("/face-analysis/history");
    return data;
  } catch (err) {
    return rejectWithValue(extractErrorMessage(err, "Failed to load analysis history."));
  }
});

export const fetchRecommendations = createAsyncThunk(
  "ai/recommendations",
  async (analysisId, { rejectWithValue }) => {
    try {
      const { data } = await axiosClient.get(`/recommendations/${analysisId}`);
      return data;
    } catch (err) {
      return rejectWithValue(extractErrorMessage(err, "Failed to load recommendations."));
    }
  }
);

export const fetchHairstyles = createAsyncThunk(
  "ai/hairstyles",
  async (params = {}, { rejectWithValue }) => {
    try {
      const { data } = await axiosClient.get("/hairstyles", { params });
      return data;
    } catch (err) {
      return rejectWithValue(extractErrorMessage(err, "Failed to load hairstyles."));
    }
  }
);

export const fetchFavorites = createAsyncThunk("ai/favorites", async (_, { rejectWithValue }) => {
  try {
    const { data } = await axiosClient.get("/recommendations/favorites/list");
    return data;
  } catch (err) {
    return rejectWithValue(extractErrorMessage(err, "Failed to load favourites."));
  }
});

export const toggleFavoriteHairstyle = createAsyncThunk(
  "ai/toggleFavorite",
  async ({ hairstyleId, isFavorited, faceAnalysisId }, { rejectWithValue }) => {
    try {
      if (isFavorited) {
        await axiosClient.delete(`/recommendations/favorites/${hairstyleId}`);
        return { hairstyleId, removed: true };
      }
      const { data } = await axiosClient.post(`/recommendations/favorites/${hairstyleId}`, {
        face_analysis_id: faceAnalysisId || null,
      });
      return { hairstyleId, removed: false, favorite: data };
    } catch (err) {
      return rejectWithValue(extractErrorMessage(err, "Could not update favourites."));
    }
  }
);

const aiSlice = createSlice({
  name: "ai",
  initialState: {
    currentAnalysis: null,
    history: [],
    recommendations: [],
    hairstyles: [],
    favorites: [],
    selectedHairstyle: null,
    analyzing: false,
    error: null,
  },
  reducers: {
    setSelectedHairstyle(state, action) {
      state.selectedHairstyle = action.payload;
    },
    setCurrentAnalysis(state, action) {
      state.currentAnalysis = action.payload;
    },
    clearAIError(state) {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(analyzeFacePhoto.pending, (state) => {
        state.analyzing = true;
        state.error = null;
      })
      .addCase(analyzeFacePhoto.fulfilled, (state, action) => {
        state.analyzing = false;
        state.currentAnalysis = action.payload;
        state.history = [action.payload, ...state.history];
      })
      .addCase(analyzeFacePhoto.rejected, (state, action) => {
        state.analyzing = false;
        state.error = action.payload;
      })
      .addCase(fetchAnalysisHistory.fulfilled, (state, action) => {
        state.history = action.payload;
        if (!state.currentAnalysis && action.payload.length > 0) {
          state.currentAnalysis = action.payload[0];
        }
      })
      .addCase(fetchRecommendations.fulfilled, (state, action) => {
        state.recommendations = action.payload;
        const chosen = action.payload.find((r) => r.is_selected);
        if (chosen && !state.selectedHairstyle) {
          state.selectedHairstyle = chosen.hairstyle;
        }
      })
      .addCase(fetchHairstyles.fulfilled, (state, action) => {
        state.hairstyles = action.payload;
      })
      .addCase(fetchFavorites.fulfilled, (state, action) => {
        state.favorites = action.payload;
      })
      .addCase(toggleFavoriteHairstyle.fulfilled, (state, action) => {
        if (action.payload.removed) {
          state.favorites = state.favorites.filter(
            (f) => f.hairstyle_id !== action.payload.hairstyleId
          );
        } else if (action.payload.favorite) {
          state.favorites = [action.payload.favorite, ...state.favorites];
        }
      });
  },
});

export const { setSelectedHairstyle, setCurrentAnalysis, clearAIError } = aiSlice.actions;
export default aiSlice.reducer;
