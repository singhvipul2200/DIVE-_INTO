
const aiService = require("../AI Services/aiServices");
const ConversationAnalysis = require(
  "../modules/conversationAnalysis.model"
);


// Analyze Conversation
exports.analyzeConversation = async (req, res) => {
  try {
    const { lead_id, bde_id, conversation_text } = req.body;

    // Lead ID and conversation text are required.
    // BDE ID is optional.
    if (
      !lead_id?.trim() ||
      !conversation_text?.trim()
    ) {
      return res.status(400).json({
        success: false,
        message: "Lead ID and conversation text are required",
      });
    }

    const result = await aiService.analyzeConversation({
      lead_id: lead_id.trim(),
      bde_id: bde_id?.trim() || undefined,
      conversation_text: conversation_text.trim(),
    });

    if (!result) {
      return res.status(503).json({
        success: false,
        message: "Conversation AI service is disabled",
      });
    }

   // Fetch previous conversation analysis
const existingAnalysis = await ConversationAnalysis.findOne({
  lead_id: lead_id.trim(),
  bde_id: bde_id?.trim() || undefined,
}).lean();

// Get latest 3 motive summaries
const motiveHistory = existingAnalysis?.motive_history || [];

const latestMotiveSummaries = motiveHistory
  .slice(-3)
  .reverse();

// Return response
return res.status(200).json({
  success: true,
  data: result,
  latest_motive_summaries: latestMotiveSummaries,
});
  } catch (error) {
    console.error(
      "Conversation Analysis Controller Error:",
      error.response?.data || error.message
    );

    return res.status(error.response ? 502 : 503).json({
      success: false,
      message: "Conversation analysis failed",
      error: error.response?.data?.detail || error.message,
    });
  }
};

// Ask a question about a conversation
exports.askConversation = async (req, res) => {
  try {
    const { conversation_text, question } = req.body;

    if (!conversation_text?.trim() || !question?.trim()) {
      return res.status(400).json({
        success: false,
        message: "Conversation text and question are required",
      });
    }

    const result = await aiService.askConversation({
      conversation_text: conversation_text.trim(),
      question: question.trim(),
    });

    if (!result) {
      return res.status(503).json({
        success: false,
        message: "Conversation AI service is disabled",
      });
    }

    return res.status(200).json({
      success: true,
      data: result,
    });
  } catch (error) {
    console.error(
      "Ask Conversation Controller Error:",
      error.response?.data || error.message
    );

    return res.status(error.response ? 502 : 503).json({
      success: false,
      message: "Failed to get an answer from AI service",
      error: error.response?.data?.detail || error.message,
    });
  }
};

// Save / Update Conversation Analysis
exports.saveConversationAnalysis = async (req, res) => {
  try {
    const analysis = req.body.data || req.body;

    const {
      lead_id,
      bde_id,
      sales_stage,
      priority,
      recommended_action,
      conversation_mode,
      motive_summary,
      scheduled_followup_date,
      scheduled_followup_time,
      follow_up_days,
      reminder,
      client_pain_points,
      client_recommendations,
      history_used,
    } = analysis;

    // Validation
    if (!lead_id) {
      return res.status(400).json({
        success: false,
        message: "Lead ID is required",
      });
    }

    // Find existing analysis
    const existingAnalysis = await ConversationAnalysis.findOne({
      lead_id,
      bde_id,
    });

    // Prepare latest analysis data
    const updateData = {
      lead_id,
      bde_id,
      sales_stage,
      priority,
      recommended_action,
      conversation_mode,
      motive_summary,
      scheduled_followup_date,
      scheduled_followup_time,
      follow_up_days,
      reminder,
      client_pain_points,
      client_recommendations,
      history_used,
    };

    let savedAnalysis;

    if (existingAnalysis) {

      // Preserve previous motive summaries
      let motiveHistory = existingAnalysis.motive_history || [];

      // Add new motive summary
      if (motive_summary) {
        motiveHistory.push({
          motive_summary,
          createdAt: new Date(),
        });
      }

      // Keep latest 3 summaries
      motiveHistory = motiveHistory.slice(-3);

      updateData.motive_history = motiveHistory;

      // Update existing document
      savedAnalysis = await ConversationAnalysis.findOneAndUpdate(
        {
          lead_id,
          bde_id,
        },
        {
          $set: updateData,
        },
        {
          new: true,
          runValidators: true,
        }
      );

    } else {

      // Create first analysis
      savedAnalysis = await ConversationAnalysis.create({
        ...updateData,
        motive_history: motive_summary
          ? [{
              motive_summary,
              createdAt: new Date(),
            }]
          : [],
      });
    }

    return res.status(200).json({
      success: true,
      message: existingAnalysis
        ? "Conversation analysis updated successfully"
        : "Conversation analysis saved successfully",
      data: savedAnalysis,
    });

  } catch (error) {
    console.error("Save Conversation Analysis Error:", error);

    return res.status(500).json({
      success: false,
      message: "Failed to save conversation analysis",
      error: error.message,
    });
  }
};




