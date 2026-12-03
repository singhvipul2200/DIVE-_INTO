// const mongoose = require("mongoose");

// const leadSchema = new mongoose.Schema({
//   "Lead Name": {
//     type: String,
//     required: true,
//     trim: true
//   },
//   "Website": {
//     type: String,
//     trim: true,
//     default: ""
//   },
//   "Website Available": {
//     type: String,
//     enum: ["Yes", "No"],
//     default: "No"
//   },
//   "Phone": {
//     type: String,
//     trim: true,
//     default: ""
//   },
//   "Source": {
//     type: String,
//     default: ""
//   },
//   "Location": {
//     type: String,
//     trim: true,
//     default: ""
//   },
//   "Industry": {
//     type: String,
//     trim: true,
//     default: ""
//   },
//   "Email": {
//     type: String,
//     trim: true,
//     lowercase: true,
//     default: ""
//   },
  
//   // Website Analysis Fields

// leadScore: {
//   type: Number,
//   default: null
// },

// leadPriority: {
//   type: String,
//   enum: ["Hot", "Warm", "Cold"],
//   default: null
// },

// recommendedServices: {
//   type: [String],
//   default: []
// },

// lighthouseIssues: {
//   type: mongoose.Schema.Types.Mixed,
//   default: null
// },

// networkIssues: {
//   type: mongoose.Schema.Types.Mixed,
//   default: null
// },

// websiteAnalyzedAt: {
//   type: Date,
//   default: null
// }
// }, {
//   timestamps: true
// });

// module.exports = mongoose.model("Lead", leadSchema);




const mongoose = require("mongoose");

const leadSchema = new mongoose.Schema({

  // Existing fields
  "lead Name": {
    type: String,
    trim: true
  },

  "website": {
    type: String,
    trim: true,
    default: ""
  },

  "website Available": {
    type: String,
    enum: ["Yes", "No"],
    default: "No"
  },

  "phone": {
    type: String,
    trim: true,
    default: ""
  },

  "source": {
    type: String,
    default: ""
  },

  "location": {
    type: String,
    trim: true,
    default: ""
  },

  "industry": {
    type: String,
    trim: true,
    default: ""
  },

  "email": {
    type: String,
    trim: true,
    lowercase: true,
    default: ""
  },

  // Existing CRM fields (lowercase)
  name: String,
  email: {
    type: String,
    lowercase: true,
    trim: true
  },
  phone: String,
  website: String,
  source: String,
  location: String,
  industry: String,
  leadId: String,
  status: String,
  priority: String,

  // Website Analysis Fields
  leadScore: {
    type: Number,
    default: null
  },

  leadPriority: {
    type: String,
    enum: ["Hot", "Warm", "Cold"],
    default: null
  },

  recommendedServices: {
    type: [String],
    default: []
  },

  lighthouseIssues: {
    type: mongoose.Schema.Types.Mixed,
    default: null
  },

  networkIssues: {
    type: mongoose.Schema.Types.Mixed,
    default: null
  },

  websiteAnalyzedAt: {
    type: Date,
    default: null
  }

}, {
  timestamps: true
});

module.exports = mongoose.model("Lead", leadSchema);
