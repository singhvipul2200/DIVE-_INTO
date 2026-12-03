

const crypto = require("crypto");
const LeadData = require("../modules/leads.model");
const mongoose = require("mongoose");
const ConversationAnalysis = require("../modules/conversationAnalysis.model")


// For lead create in DB
// exports.saveLead = async (req, res) => {
//   try {
//     const data = req.body;

//     const leadName = data["Lead Name"] || data.leadName;

//     if (!leadName) {
//       return res.status(400).json({
//         success: false,
//         message: "Lead Name is required",
//       });
//     }

//     // Duplicate check: Lead Name only
//     const existingLead = await LeadData.findOne({
//       leadName: { $regex: `^${leadName.trim().replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}$`, $options: "i" },
//     });

//     if (existingLead) {
//       return res.status(409).json({
//         success: false,
//         message: "Lead already exists",
//         lead: existingLead,
//       });
//     }
//     console.log("BACKEND RECEIVED BODY:", req.body);

//     const newLead = await LeadData.create({
//       leadId: crypto.randomUUID(),
//       leadName: leadName.trim(),
//       website: data.Website || data.website || "",
//       websiteAvailable:
//         data["Website Available"] || data.websiteAvailable || "No",
//       phone: data.Phone || data.phone || "",
//       email: data.Email || data.email || "",
//       source: data.Source || data.source || "Manual",
//       location: data.Location || data.location || "",
//       industry: data.Industry || data.industry || "",
//     });

//     return res.status(201).json({
//       success: true,
//       message: "Lead saved successfully",
//       lead: newLead,
//     });
//   } catch (error) {
//     console.error("Save Lead Error:", error);

//     return res.status(500).json({
//       success: false,
//       message: "Failed to save lead",
//     });
//   }
// };

// For lead create in DB
exports.saveLead = async (req, res) => {
  try {
    const data = req.body;

    const leadName = data["Lead Name"] || data.leadName;

    if (!leadName) {
      return res.status(400).json({
        success: false,
        message: "Lead Name is required",
      });
    }

    // Duplicate check: Lead Name only
    const existingLead = await LeadData.findOne({
      leadName: {
        $regex: `^${leadName.trim().replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}$`,
        $options: "i",
      },
    });

    if (existingLead) {
      return res.status(409).json({
        success: false,
        message: "Lead already exists",
        lead: existingLead,
      });
    }

    console.log("BACKEND RECEIVED BODY:", req.body);

    // ===============================
    // Sequential Lead ID Generation
    // Format: DTGNX2026001
    // ===============================
    const companyCode = "DTGNX";
    const year = new Date().getFullYear();

    const prefix = `${companyCode}${year}`;

    // Find the last lead created for current company and year
    const lastLead = await LeadData.findOne({
      leadId: { $regex: `^${prefix}\\d{3}$` },
    }).sort({ leadId: -1 });

    let nextNumber = 1;

    if (lastLead && lastLead.leadId) {
      const lastNumber = parseInt(
        lastLead.leadId.slice(prefix.length),
        10
      );

      if (!isNaN(lastNumber)) {
        nextNumber = lastNumber + 1;
      }
    }

    // Generate final Lead ID
    const leadId = `${prefix}${String(nextNumber).padStart(3, "0")}`;

    const newLead = await LeadData.create({
      leadId,
      leadName: leadName.trim(),
      website: data.Website || data.website || "",
      websiteAvailable:
        data["Website Available"] || data.websiteAvailable || "No",
      phone: data.Phone || data.phone || "",
      email: data.Email || data.email || "",
      source: data.Source || data.source || "Manual",
      location: data.Location || data.location || "",
      industry: data.Industry || data.industry || "",
    });

    return res.status(201).json({
      success: true,
      message: "Lead saved successfully",
      lead: newLead,
    });
  } catch (error) {
    console.error("Save Lead Error:", error);

    return res.status(500).json({
      success: false,
      message: "Failed to save lead",
    });
  }
};


//For Get all Lead
exports.getAllLeads = async(req,res)=>{
  try {
    const leads = await LeadData.find();
    return res.status(200).json({
      success : true,
      count : leads.length,
      data : leads
    })
  } catch (error) {
    console.error("Get All Leads Error : ", error)
    
 return res.status(500).json({
      success: false,
      message: "Failed to fetch leads",
      error: error.message,
    });
  }
};



// For Delete Lead
// exports.deleteLead = async (req, res) => {
//   try {
//     const { id } = req.params;

//     if (!id) {
//       return res.status(400).json({
//         success: false,
//         message: "Lead ID is required",
//       });
//     }

//     let deletedLead;

//     // Check whether ID is MongoDB ObjectId or UUID
//     if (mongoose.Types.ObjectId.isValid(id)) {
//       deletedLead = await LeadData.findByIdAndDelete(id);
//     } else {
//       deletedLead = await LeadData.findOneAndDelete({
//         leadId: id,
//       });
//     }

//     if (!deletedLead) {
//       return res.status(404).json({
//         success: false,
//         message: "Lead not found",
//       });
//     }

//     return res.status(200).json({
//       success: true,
//       message: "Lead deleted successfully",
//       data: deletedLead,
//     });

//   } catch (error) {
//     console.error("Delete Lead Error:", error);

//     return res.status(500).json({
//       success: false,
//       message: "Failed to delete lead",
//       error: error.message,
//     });
//   }
// };


exports.deleteLead = async (req, res) => {
  try {
    const { id } = req.params;

    if (!id) {
      return res.status(400).json({
        success: false,
        message: "Lead ID is required",
      });
    }

    let deletedLead;

    // Check whether ID is MongoDB ObjectId or UUID
    if (mongoose.Types.ObjectId.isValid(id)) {
      deletedLead = await LeadData.findByIdAndDelete(id);
    } else {
      deletedLead = await LeadData.findOneAndDelete({
        leadId: id,
      });
    }

    if (!deletedLead) {
      return res.status(404).json({
        success: false,
        message: "Lead not found",
      });
    }

    // Delete associated conversation analysis
    await ConversationAnalysis.deleteMany({
      lead_id: id,
    });

    return res.status(200).json({
      success: true,
      message: "Lead deleted successfully",
      data: deletedLead,
    });

  } catch (error) {
    console.error("Delete Lead Error:", error);

    return res.status(500).json({
      success: false,
      message: "Failed to delete lead",
      error: error.message,
    });
  }
};



