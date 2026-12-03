const aiServices = require("../AI Services/aiServices");
const LeadData = require("../modules/leads.model");
const mongoose = require("mongoose");

exports.analyzeWebsite = async (req, res) => {
  try {
    const { leads } = req.body;

    if (!Array.isArray(leads) || leads.length === 0) {
      return res.status(400).json({
        success: false,
        message: "Leads array is required",
      });
    }

    for (const lead of leads) {
      if (
        typeof lead["Lead Name"] !== "string" ||
        !lead["Lead Name"].trim() ||
        typeof lead.Website !== "string" ||
        !lead.Website.trim()
      ) {
        return res.status(400).json({
          success: false,
          message: "Each lead must have Lead Name and Website",
        });
      }

      let url;

      try {
        url = new URL(lead.Website);
      } catch {
        return res.status(400).json({
          success: false,
          message: `Invalid website URL: ${lead.Website}`,
        });
      }

      if (!["http:", "https:"].includes(url.protocol)) {
        return res.status(400).json({
          success: false,
          message: "Only HTTP and HTTPS URLs are allowed",
        });
      }
    }

    // Send selected leads to AI service
    const aiResponse = await aiServices.analyzeWebsite({
      leads,
    });

  

    return res.status(200).json(aiResponse);
  } catch (error) {
    console.error("Website analysis controller:", error.message);

    return res.status(502).json({
      success: false,
      message: "Website analysis failed",
    });
  }
};


// Save Website Analysis for an existing lead
exports.saveWebsiteAnalysis = async (req, res) => {
  try {
    const id = req.params.id || req.body.leadId;
    const { websiteAnalysis } = req.body;

    if (!id) {
      return res.status(400).json({
        success: false,
        message: "Lead ID is required",
      });
    }

    if (
      !websiteAnalysis ||
      typeof websiteAnalysis !== "object" ||
      Array.isArray(websiteAnalysis)
    ) {
      return res.status(400).json({
        success: false,
        message: "Valid website analysis data is required",
      });
    }

    let updatedLead;

    // MongoDB ObjectId or UUID
    if (mongoose.Types.ObjectId.isValid(id)) {
      updatedLead = await LeadData.findByIdAndUpdate(
        id,
        {
          $set: {
            websiteAnalysis: websiteAnalysis,
            websiteAnalysisSavedAt: new Date(),
          },
        },
        { new: true, runValidators: true }
      );
    } else {
      updatedLead = await LeadData.findOneAndUpdate(
        { leadId: id },
        {
          $set: {
            websiteAnalysis: websiteAnalysis,
            websiteAnalysisSavedAt: new Date(),
          },
        },
        { new: true, runValidators: true }
      );
    }

    if (!updatedLead) {
      return res.status(404).json({
        success: false,
        message: "Lead not found",
      });
    }

    return res.status(200).json({
      success: true,
      message: "Website analysis saved successfully",
      data: updatedLead,
    });
  } catch (error) {
    console.error("Save Website Analysis Error:", error);

    return res.status(500).json({
      success: false,
      message: "Failed to save website analysis",
      error: error.message,
    });
  }
};


