

const axios = require("axios");
const dotenv = require("dotenv");

dotenv.config();

// Python AI service URLs
const LEAD_GENERATION_URL =
  process.env.LEAD_GENERATION_URL || "http://127.0.0.1:8000";

const LEAD_SCORING_URL =
  process.env.LEAD_SCORING_URL || "http://127.0.0.1:8001";

const CONVERSATION_AI_URL =
  process.env.CONVERSATION_AI_URL || "http://127.0.0.1:8002";

const CONVERSION_URL =
  process.env.CONVERSION_URL || "http://127.0.0.1:8003";

const AI_SERVICE_ENABLED = process.env.AI_SERVICE_ENABLED === "true";

// const CONVERSATION_AI_SERVICE_ENABLED =
//   process.env.CONVERSATION_AI_SERVICE_ENABLED === "true" ||
//   (process.env.CONVERSATION_AI_SERVICE_ENABLED !== "false" &&
//     AI_SERVICE_ENABLED);

class AiServices {
  constructor() {
    const createClient = (baseURL) =>
      axios.create({
        baseURL,
        timeout: 0,
        headers: {
          "Content-Type": "application/json",
        },
      });

    // Lead Generation
    this.leadGenerationClient = createClient(LEAD_GENERATION_URL);

    // Lead Scoring / Website Analysis
    this.leadScoringClient = createClient(LEAD_SCORING_URL);

    // Conversation Intelligence
    this.conversationClient = createClient(CONVERSATION_AI_URL);

    // Lead Conversion Prediction
    this.conversionClient = createClient(CONVERSION_URL);
  }

  // Check all AI services
  async checkHealth() {
    if (!AI_SERVICE_ENABLED) {
      return { status: "disabled" };
    }

    const services = [
      {
        name: "Lead Generation",
        client: this.leadGenerationClient,
      },
      {
        name: "Lead Scoring",
        client: this.leadScoringClient,
      },
      {
        name: "Conversation Intelligence",
        client: this.conversationClient,
      },
      {
        name: "Lead Conversion Prediction",
        client: this.conversionClient,
      },
    ];

    const results = await Promise.all(
      services.map(async ({ name, client }) => {
        try {
          const response = await client.get("/");

          return {
            service: name,
            status: "up",
            data: response.data,
          };
        } catch (error) {
          return {
            service: name,
            status: "down",
            error: error.response?.data || error.message,
          };
        }
      })
    );

    return {
      status: results.every((item) => item.status === "up")
        ? "up"
        : "partial",
      services: results,
    };
  }

  // Lead Generation
  async LeadGeneration(leadData) {
    if (!AI_SERVICE_ENABLED) {
      return { status: "disabled" };
    }

    try {
      const payload = {
        location: leadData.location,
        industry: leadData.industry,
        num_leads: Number(leadData.num_leads),
        existing_leads: leadData.existing_leads || [],
      };

      const response = await this.leadGenerationClient.post(
        "/api/v1/leads/generate",
        payload
      );

      return response.data;
    } catch (error) {
      console.error(
        "[AI Service] Lead Generation failed:",
        error.response?.status,
        error.response?.data || error.message
      );

      throw error;
    }
  }

  // Conversation Intelligence - Analyze Conversation
  async analyzeConversation(data) {
    if (!AI_SERVICE_ENABLED) {
      return { status: "disabled" };
    }

    try {
      const payload = {
        lead_id: data.lead_id,
        conversation_text: data.conversation_text,
      };

      // BDE ID is optional
      if (data.bde_id) {
        payload.bde_id = data.bde_id;
      }

      const response = await this.conversationClient.post(
        "/analyze-conversation",
        payload
      );

      return response.data;
    } catch (error) {
      console.error(
        "[AI Service] Conversation analysis failed:",
        error.response?.status,
        error.response?.data || error.message
      );

      throw error;
    }
  }

  // Ask about a conversation
  async askConversation(data) {
    if (!CONVERSATION_AI_SERVICE_ENABLED) {
      return null;
    }

    try {
      const response = await this.conversationClient.post(
        "/ask-conversation",
        {
          conversation_text: data.conversation_text,
          question: data.question,
        }
      );

      return response.data;
    } catch (error) {
      console.error(
        "[AI Service] Ask conversation failed:",
        error.response?.status,
        error.response?.data || error.message
      );

      throw error;
    }
  }

  // Website Analysis / Lead Scoring
  async analyzeWebsite(payload) {
    if (!AI_SERVICE_ENABLED) {
      return { status: "disabled" };
    }

    try {
      console.log("[Website Analysis] URL:", LEAD_SCORING_URL);

      console.log(
        "[Website Analysis] Payload:",
        JSON.stringify(payload, null, 2)
      );

      const response = await this.leadScoringClient.post(
        "/api/v1/leads/analyze-selected",
        payload
      );

      return response.data;
    } catch (error) {
      console.error("[AI Service] Website analysis failed:", {
        message: error.message,
        status: error.response?.status,
        responseData: error.response?.data,
        responseText: error.response?.statusText,
        url: error.config?.url,
      });

      throw error;
    }
  }

  // Lead Conversion Prediction
 
async predictLeadConversion(data) {
  if (!AI_SERVICE_ENABLED) {
    return null;
  }

  try {
    const payload = {
      lead_id: data.lead_id,
      client_budget: data.client_budget ?? null,
      industry_type: data.industry_type ?? "",
      meeting_count: data.meeting_count ?? 0,
      sales_stage: data.sales_stage ?? "",
      priority: data.priority ?? "",
      client_pain_points: data.client_pain_points ?? "",
      motive_summary: data.motive_summary ?? "",
      recommended_actions: data.recommended_actions ?? "",
      reminder_status: data.reminder_status ?? "",
    };

    console.log(
      "Sending Payload to Conversion Model:",
      JSON.stringify(payload, null, 2)
    );

    const response = await this.conversionClient.post(
      "/predict",
      payload
    );

    console.log("AI Model Response:", response.data);

    return response.data;

  } catch (error) {
    console.error(
      "[AI Service] Conversion Prediction Error:",
      error.response?.status,
      JSON.stringify(error.response?.data || error.message, null, 2)
    );

    throw error;
  }
}

}

module.exports = new AiServices();