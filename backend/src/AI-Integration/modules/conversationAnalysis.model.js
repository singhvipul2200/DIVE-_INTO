const mongoose = require("mongoose");

const conversationAnalysisSchema = new mongoose.Schema(
  {
    lead_id: {
      type: String,
      required: true,
    },

    bde_id: {
      type: String,
    },

    sales_stage: {
      type: String,
      default: "",
    },

    priority: {
      type: String,
      default: "",
    },

    recommended_action: {
      type: String,
      default: "",
    },

    conversation_mode: {
      type: String,
      default: "",
    },

    
motive_history: [
  {
    motive_summary: {
      type: String,
    },
    createdAt: {
      type: Date,
      default: Date.now,
    },
  },
],


    scheduled_followup_date: {
      type: String,
      default: null,
    },

    scheduled_followup_time: {
      type: String,
      default: null,
    },

    follow_up_days: {
      type: Number,
      default: 0,
    },

    reminder: {
      status: {
        type: String,
        default: "NOT_SCHEDULED",
      },
      days_remaining: {
        type: Number,
        default: null,
      },
      reminder_message: {
        type: String,
        default: "",
      },
    },

    client_pain_points: {
      type: [String],
      default: [],
    },

    client_recommendations: {
      type: [String],
      default: [],
    },

    history_used: {
      type: Number,
      default: 0,
    },
  },
  { timestamps: true }
);

module.exports = mongoose.model(
  "ConversationAnalysis",
  conversationAnalysisSchema
);