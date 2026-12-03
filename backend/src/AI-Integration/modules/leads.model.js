const mongoose = require("mongoose");

const leadsSchema = new mongoose.Schema(
  {
    leadId: {
      type: String,
      required: true,
      unique: true,
    },
    leadName: {
      type: String,
      required: true,
      trim: true,
    },
    website: { type: String, trim: true, default: "" },
    websiteAvailable: {
      type: String,
      enum: ["Yes", "No"],
      default: "No",
    },
    phone: { type: String, trim: true, default: "" },
    email: {
      type: String,
      trim: true,
      lowercase: true,
      default: "",
    },
    source: { type: String, default: "Manual" },
    location: { type: String, trim: true, default: "" },
    industry: { type: String, trim: true, default: "" },
    websiteAnalysis: {
  type: mongoose.Schema.Types.Mixed,
  default: null,
},

websiteAnalysisSavedAt: {
  type: Date,
  default: null,
},
  },
  { timestamps: true }
);

module.exports = mongoose.model("LeadData", leadsSchema);