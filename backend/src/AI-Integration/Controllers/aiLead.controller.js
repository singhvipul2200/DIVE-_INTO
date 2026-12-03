

const aiService = require("../AI Services/aiServices");
const LeadData = require("../modules/leads.model");

exports.generateLeads = async (req, res) => {
  try {
    const { location, industry, num_leads } = req.body;

    if (
      !location ||
      !industry ||
      num_leads == null ||
      !Number.isInteger(Number(num_leads)) ||
      Number(num_leads) < 1
    ) {
      return res.status(400).json({
        success: false,
        message: "Valid location, industry and num_leads are required",
      });
    }

    // 1. Fetch existing leads from MongoDB
    const dbLeads = await LeadData.find({})
      .select(
        "name leadName email phone location companyName companyWebsite website websiteAvailable source industry"
      )
      .lean();

    // 2. Convert database fields to AI model format
    const existingLeads = dbLeads.map((lead) => ({
      "Lead Name":
        lead.leadName || lead.companyName || lead.name || "",
      Website: lead.website || lead.companyWebsite || "",
      "Website Available":
        lead.websiteAvailable ||
        ((lead.website || lead.companyWebsite) ? "Yes" : "No"),
      Phone: lead.phone || "",
      Source: lead.source || "Database",
      Location: lead.location || "",
      Industry: lead.industry || industry,
      Email: lead.email || lead.companyEmail || "",
    }));

    // 3. Send formatted leads to AI service
    const result = await aiService.LeadGeneration({
      location,
      industry,
      num_leads: Number(num_leads),
      existing_leads: existingLeads,
    });

    return res.status(200).json({
      success: true,
      existing_leads_count: existingLeads.length,
      data: result,
    });
  } catch (error) {
    console.error(
      "Lead generation error:",
      error.response?.data || error.message
    );

    return res.status(502).json({
      success: false,
      message: "AI service request failed",
    });
  }
};
