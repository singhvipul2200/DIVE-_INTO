
const aiService = require("../../../utils/aiService");

exports.generateFromQuery = async (req, res) => {
  try {
    const {
      query,
      location,
      industry,
      max_results = 10,
      persist = true,
    } = req.body;

    // Use location and industry directly if provided.
    // Otherwise, extract them from a query like:
    // "Healthcare clinics in Indore"
    let finalLocation = location;
    let finalIndustry = industry;

   
if (query && (!finalLocation || !finalIndustry)) {
  const match = query.match(/^(.+?)\s+in\s+(.+)$/i);

  if (match) {
    const queryIndustry = match[1].trim();
    finalLocation = finalLocation || match[2].trim();

    // Prefer the selected industry from the frontend.
    if (!finalIndustry) {
      if (/healthcare|clinics?|hospitals?/i.test(queryIndustry)) {
        finalIndustry = "Healthcare";
      } else if (/restaurants?/i.test(queryIndustry)) {
        finalIndustry = "Restaurants";
      } else if (/education|schools?|colleges?/i.test(queryIndustry)) {
        finalIndustry = "Education";
      } else if (/technology|software|it services?/i.test(queryIndustry)) {
        finalIndustry = "Technology";
      } else if (/real estate|property/i.test(queryIndustry)) {
        finalIndustry = "Real Estate";
      } else {
        finalIndustry = queryIndustry;
      }
    }
  }
}


    if (!finalLocation || !finalIndustry) {
      return res.status(400).json({
        success: false,
        message:
          'Please provide industry and location, or use a query like "Healthcare clinics in Indore".',
      });
    }

    const result = await aiService.generateLeadsFromQuery({
      location: finalLocation,
      industry: finalIndustry,
      max_results,
      persist,
    });

    if (!result) {
      return res.status(503).json({
        success: false,
        message: "AI Lead Generation service unavailable",
      });
    }

    // Keep the Python AI response structure intact for now.
    return res.status(200).json(result);
  } catch (error) {
    console.error("Lead Generation Query Error:", error);

    return res.status(500).json({
      success: false,
      message: "Error generating leads from query",
      error: error.message,
    });
  }
};

exports.qualifyResults = async (req, res) => {
  try {
    const { query, search_results, max_results = 10, persist = true } = req.body;

    if (!search_results || !Array.isArray(search_results)) {
      return res.status(400).json({
        success: false,
        message: "search_results array is required",
      });
    }

    const result = await aiService.qualifySearchResults({
      query,
      search_results,
      max_results,
      persist,
    });

    if (!result) {
      return res.status(503).json({
        success: false,
        message: "AI Lead Qualification service unavailable",
      });
    }

    return res.status(200).json({ success: true, data: result });
  } catch (error) {
    console.error("Lead Qualification Error:", error);

    return res.status(500).json({
      success: false,
      message: "Error qualifying search results",
      error: error.message,
    });
  }
};

exports.getDashboard = async (req, res) => {
  try {
    const { limit = 100, category } = req.query;

    const result = await aiService.getLeadGenerationDashboard({
      limit,
      category,
    });

    if (!result) {
      return res.status(503).json({
        success: false,
        message: "AI Lead Generation Dashboard service unavailable",
      });
    }

    return res.status(200).json(result);
  } catch (error) {
    console.error("Lead Generation Dashboard Error:", error);

    return res.status(500).json({
      success: false,
      message: "Error fetching dashboard data",
      error: error.message,
    });
  }
};
