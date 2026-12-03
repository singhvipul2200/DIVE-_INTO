
const express = require("express");
const router = express.Router();

const {
  analyzeConversation,
  askConversation,saveConversationAnalysis,
} = require("../Controllers/aiConversation.controller");

const { generateLeads } = require("../Controllers/aiLead.controller");
const { analyzeWebsite, saveWebsiteAnalysis } = require("../Controllers/aiWebsiteAnalyze.Controller");
const { saveLead, getAllLeads, deleteLead } = require("../Controllers/lead.controller");
const {predictLeadConversion} = require("../Controllers/aiConversion.controller")


// ==================== Conversation Intelligence APIs ====================
router.post("/analyze-conversation", analyzeConversation);
router.post("/ask-conversation", askConversation);
router.post("/save-conversation-analysis",saveConversationAnalysis);
// router.get("/latest-motive-summaries/:lead_id",getLatestMotiveSummaries);


// ==================== Lead Generation API ====================
router.post("/leads-generate", generateLeads);


// ==================== Website Analysis API ====================
router.post("/analyze-website", analyzeWebsite);
router.post("/save-website-analysis", saveWebsiteAnalysis);


// ==================== Lead Conversion Prediction API ====================
router.post("/predict-lead-conversion", predictLeadConversion);


// ==================== Lead Management APIs ====================
router.post("/save-lead", saveLead);
router.get("/get-leads", getAllLeads);
router.delete("/delete-lead/:id", deleteLead);



module.exports = router;