const express = require("express");
const router = express.Router();

const {
  createLead,
  getLeads,
  getSingleLead,
  updateLead,
  deleteLead,
  getLeadInsights,
  generateLeadEmail,
  saveWebsiteAnalysis
} = require("../controllers/leadController");

const { protect } = require("../../../middleware/auth.middleware");
const { authorizeRoles } = require("../../../middleware/role.middleware");

/* ================= ROUTES ================= */

// Create Lead
router.post("/", protect, createLead);

// Get All Leads
router.get("/", protect, authorizeRoles("ADMIN", "MANAGER", "BDE"), getLeads);

// Get Single Lead
router.get("/:id", protect, getSingleLead);

// Update Lead
router.put("/:id", protect, updateLead);

// Delete Lead
router.delete("/:id", protect, authorizeRoles("ADMIN"), deleteLead);

// Get AI Insights for Lead
router.get("/:id/insights", protect, getLeadInsights);

// Generate AI Follow-up Email for Lead
router.post("/:id/email/generate", protect, generateLeadEmail);

// Save Website Analysis to Existing Lead
router.patch(
  "/:id/website-analysis",saveWebsiteAnalysis
);

module.exports = router;
