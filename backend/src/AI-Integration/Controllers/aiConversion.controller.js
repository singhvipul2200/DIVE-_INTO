
const aiService = require("../AI Services/aiServices");

const ConversationAnalysis = require(
  "../modules/conversationAnalysis.model"
);

const LeadData = require("../modules/leads.model");

// Lead Conversion Prediction
exports.predictLeadConversion = async (req, res) => {
  try {
    const {
      lead_id,
      client_budget,
      meeting_count,
    } = req.body;

    // 1. Validate Lead ID
    if (
      !lead_id ||
      typeof lead_id !== "string" ||
      !lead_id.trim()
    ) {
      return res.status(400).json({
        success: false,
        message: "Valid lead_id is required",
      });
    }

    // 2. Validate Meeting Count
    const meetings = Number(meeting_count);

    if (
      meeting_count === undefined ||
      meeting_count === null ||
      meeting_count === "" ||
      !Number.isInteger(meetings) ||
      meetings < 0 ||
      meetings > 1000
    ) {
      return res.status(400).json({
        success: false,
        message: "Valid meeting_count is required (0-1000)",
      });
    }

    // 3. Validate Client Budget
    let budget = null;

    if (
      client_budget !== undefined &&
      client_budget !== null &&
      client_budget !== ""
    ) {
      budget = Number(client_budget);

      if (!Number.isFinite(budget) || budget < 0) {
        return res.status(400).json({
          success: false,
          message: "Client budget must be a valid non-negative number",
        });
      }
    }

    const cleanLeadId = lead_id.trim();

    // 4. Fetch Lead Details
    const lead = await LeadData.findOne({
      leadId: cleanLeadId,
    }).lean();

    if (!lead) {
      return res.status(404).json({
        success: false,
        message: "Lead not found in Lead Management",
      });
    }

    // 5. Fetch Latest Conversation Analysis
    const analysis = await ConversationAnalysis
      .findOne({ lead_id: cleanLeadId })
      .sort({ updatedAt: -1, createdAt: -1 })
      .lean();

    if (!analysis) {
      return res.status(404).json({
        success: false,
        message: "Conversation analysis not found for this lead. Analyze the conversation first.",
      });
    }

    // 6. Get Latest 3 Motive Summaries
    const motiveHistory = analysis.motive_history || [];

    const latestMotiveSummaries = motiveHistory
      .slice(-3)
      .reverse();

    // Get only latest motive summary for AI
    const latestMotiveSummary =
      motiveHistory.length > 0
        ? motiveHistory[motiveHistory.length - 1].motive_summary
        : analysis.motive_summary || "";

    // 7. Validate Mandatory Database Fields
    const industry = String(lead.industry || "").trim();
    const salesStage = String(analysis.sales_stage || "").trim();
    const priority = String(analysis.priority || "").trim();

    if (!industry) {
      return res.status(400).json({
        success: false,
        message: "Industry is missing in Lead Management for this lead",
      });
    }

    if (!salesStage || !priority) {
      return res.status(400).json({
        success: false,
        message: "Sales stage or priority is missing in Conversation Analysis",
      });
    }

    // 8. Convert Database Values into Strings
    const toStringValue = (value) => {
      if (value === null || value === undefined) {
        return "";
      }

      if (typeof value === "string") {
        return value;
      }

      if (Array.isArray(value)) {
        return value.join(", ");
      }

      if (typeof value === "object") {
        return JSON.stringify(value);
      }

      return String(value);
    };

    // 9. Prepare Python AI Payload
    const aiPayload = {
      lead_id: cleanLeadId,
      client_budget: budget,
      industry_type: industry,
      meeting_count: meetings,

      sales_stage: salesStage,
      priority: priority,

      client_pain_points: toStringValue(
        analysis.client_pain_points
      ),

      // Only latest motive summary goes to AI
      motive_summary: toStringValue(
        latestMotiveSummary
      ),

      recommended_actions: toStringValue(
        analysis.recommended_action
      ),

      reminder_status: toStringValue(
        analysis.reminder?.status
      ),
    };

    console.log(
      "Lead Conversion Prediction Payload:",
      aiPayload
    );

    // 10. Call Python AI Model
    const aiResponse = await aiService.predictLeadConversion(
      aiPayload
    );
    

    if (!aiResponse) {
      return res.status(503).json({
        success: false,
        message: "Lead Conversion AI service is disabled or unavailable",
      });
    }
 
    // 11. Return Prediction + Latest 3 Motive Summaries
    return res.status(200).json({
      success: true,
      message: "Lead conversion prediction completed successfully",

      data: aiResponse,

      latest_motive_summaries: latestMotiveSummaries,
    });

  } catch (error) {
    console.error(
      "Lead conversion prediction controller:",
      error.response?.data || error.message
    );

    return res.status(502).json({
      success: false,
      message: "Lead conversion prediction failed",
      error:
        error.response?.data?.detail ||
        error.message,
    });
  }
};





