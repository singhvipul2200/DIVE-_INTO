import React, { useState, useEffect } from "react";
import "./LeadConversion.css";
import DashboardLayout from "../../DashboardComponents/DashboardLayout";
import { crmService } from "../../../services/crmService";

const LeadConversion = () => {
  const [loading, setLoading] = useState(false);

  const [stats, setStats] = useState({
    total: 0,
    converted: 0,
    pending: 0,
    rate: "0.0",
  });

  const [predictionData, setPredictionData] = useState({
    leadId: "",
    budget: "",
    meetingCount: "",
  });

  const [predictionResult, setPredictionResult] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [showSuccessBanner, setShowSuccessBanner] = useState(false);

  // Load existing CRM lead statistics
  useEffect(() => {
    const fetchLeadConversionStats = async () => {
      try {
        const response = await crmService.leads.getAll();

        const leads = Array.isArray(response?.data)
          ? response.data
          : Array.isArray(response?.data?.data)
            ? response.data.data
            : [];

        const total = leads.length;

        const converted = leads.filter(lead =>
          ["Qualified", "Won", "Proposal Sent"].includes(lead.status),
        ).length;

        const pending = leads.filter(lead =>
          ["New", "Contacted"].includes(lead.status),
        ).length;

        const rate = total > 0 ? ((converted / total) * 100).toFixed(1) : "0.0";

        setStats({
          total,
          converted,
          pending,
          rate,
        });
      } catch (error) {
        console.error("Error loading lead statistics:", error);
      }
    };

    fetchLeadConversionStats();
  }, []);

  const handleChange = e => {
    const { name, value } = e.target;

    setPredictionData(prev => ({
      ...prev,
      [name]: value,
    }));
  };

  // Format conversion probability from API
  const formatProbability = value => {
    if (value === null || value === undefined || value === "") {
      return "N/A";
    }

    if (typeof value === "number") {
      return `${value <= 1 ? (value * 100).toFixed(1) : value.toFixed(1)}%`;
    }

    return String(value).includes("%") ? String(value) : `${value}%`;
  };

  // Lead Conversion Prediction API
  const handlePredict = async e => {
    e.preventDefault();

    setErrorMessage("");
    setShowSuccessBanner(false);
    setPredictionResult(null);

    const cleanLeadId = predictionData.leadId.trim();

    if (!cleanLeadId) {
      setErrorMessage("Please enter a valid Lead ID.");
      return;
    }

    if (
      predictionData.budget !== "" &&
      (!Number.isFinite(Number(predictionData.budget)) ||
        Number(predictionData.budget) < 0)
    ) {
      setErrorMessage("Client Budget cannot be negative.");
      return;
    }

    const meetingCount = Number(predictionData.meetingCount);

    if (
      predictionData.meetingCount === "" ||
      !Number.isInteger(meetingCount) ||
      meetingCount < 0 ||
      meetingCount > 1000
    ) {
      setErrorMessage("Please enter a valid Meeting Count (0–1000).");
      return;
    }

    const payload = {
      lead_id: cleanLeadId,
      client_budget:
        predictionData.budget === "" ? null : Number(predictionData.budget),
      meeting_count: meetingCount,
    };

    try {
      setLoading(true);

      const response = await crmService.leadConversion.predict(payload);

      // Axios response:
      // response.data = { success, message, data: AI prediction }
      console.log("Lead Conversion API Response:", response);

      const responseData =
        response?.success === true
          ? response
          : response?.data?.success === true
            ? response.data
            : null;

      // const result = responseData?.data;

      // if (responseData?.success && result) {
      //   setPredictionResult(result);
      //   setShowSuccessBanner(true);
      //   window.scrollTo({ top: 0, behavior: "smooth" });

      const result = responseData?.data;

      if (responseData?.success && result) {
        setPredictionResult({
          ...result,
          latest_motive_summaries: responseData.latest_motive_summaries || [],
        });

        setShowSuccessBanner(true);
        window.scrollTo({ top: 0, behavior: "smooth" });
      } else {
        throw new Error(
          response?.message ||
            response?.data?.message ||
            "Prediction response was not received.",
        );
      }
    } catch (error) {
      console.error(
        "Lead Conversion Prediction Error:",
        error.response?.data || error,
      );

      const message =
        error.response?.data?.message ||
        error.response?.data?.error?.detail ||
        error.response?.data?.detail ||
        error.message ||
        "Failed to generate lead conversion prediction.";

      setErrorMessage(message);
    } finally {
      setLoading(false);
    }
  };

  const metrics = [
    {
      title: "Total Leads",
      value: stats.total.toLocaleString(),
      icon: "👥",
      color: "#dbeafe",
      textColor: "#3b82f6",
    },
    {
      title: "Converted Leads",
      value: stats.converted.toLocaleString(),
      icon: "✅",
      color: "#dcfce7",
      textColor: "#22c55e",
    },
    {
      title: "Pending Leads",
      value: stats.pending.toLocaleString(),
      icon: "⏳",
      color: "#fef3c7",
      textColor: "#f59e0b",
    },
    {
      title: "Conversion Rate",
      value: `${stats.rate}%`,
      icon: "📈",
      color: "#fce7f3",
      textColor: "#ec4899",
    },
  ];

  const factors = predictionResult?.key_conversion_factors || [];

  return (
    <DashboardLayout>
      <div className="lead-conversion-container">
        <div className="lead-conversion-header">
          <h2>Lead Conversion Prediction</h2>
          <p>
            Predict lead conversion probability using CRM lead information and
            the latest Conversation Intelligence analysis.
          </p>
        </div>

        {showSuccessBanner && (
          <div
            style={{
              backgroundColor: "#ecfdf5",
              border: "1px solid #10b981",
              color: "#065f46",
              padding: "12px 16px",
              borderRadius: "8px",
              marginBottom: "24px",
              fontSize: "14px",
              fontWeight: "500",
            }}
          >
            ✅ Lead conversion prediction generated successfully!
          </div>
        )}

        {errorMessage && (
          <div
            style={{
              backgroundColor: "#fef2f2",
              border: "1px solid #fca5a5",
              color: "#b91c1c",
              padding: "12px 16px",
              borderRadius: "8px",
              marginBottom: "24px",
              fontSize: "14px",
            }}
          >
            ❌ {errorMessage}
          </div>
        )}

        {/* Existing CRM Metrics */}
        <div className="metrics-grid">
          {metrics.map((metric, index) => (
            <div key={index} className="metric-card">
              <div className="metric-card-header">
                <h3>{metric.title}</h3>

                <div
                  className="metric-icon-box"
                  style={{ backgroundColor: metric.color }}
                >
                  <span style={{ color: metric.textColor }}>{metric.icon}</span>
                </div>
              </div>

              <p className="metric-value">{metric.value}</p>
              <p className="metric-trend up">Live CRM Data</p>
            </div>
          ))}
        </div>

        <div className="lead-conversion-main-content">
          {/* Prediction Form */}
          <div className="conversion-form-section">
            <div className="form-title-badge">
              <span>✨ AI Lead Conversion Analysis</span>
            </div>

            <form onSubmit={handlePredict} className="conversion-form">
              <div className="prediction-inputs-section">
                <div className="form-group-title">Input Prediction Data</div>

                <div className="form-row">
                  <div className="form-group">
                    <label htmlFor="leadId">LEAD ID *</label>

                    <input
                      type="text"
                      id="leadId"
                      name="leadId"
                      value={predictionData.leadId}
                      onChange={handleChange}
                      placeholder="Enter existing CRM Lead ID"
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="budget">CLIENT BUDGET</label>

                    <input
                      type="number"
                      id="budget"
                      name="budget"
                      min="0"
                      step="any"
                      value={predictionData.budget}
                      onChange={handleChange}
                      placeholder="Enter budget (optional)"
                    />
                  </div>
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label htmlFor="meetingCount">TOTAL MEETING COUNT *</label>

                    <input
                      type="number"
                      id="meetingCount"
                      name="meetingCount"
                      min="0"
                      max="1000"
                      step="1"
                      value={predictionData.meetingCount}
                      onChange={handleChange}
                      placeholder="Enter number of meetings"
                      required
                    />
                  </div>
                </div>

                <div
                  style={{
                    background: "#eff6ff",
                    border: "1px solid #bfdbfe",
                    padding: "14px",
                    borderRadius: "8px",
                    color: "#1e40af",
                    fontSize: "13px",
                    lineHeight: "1.6",
                  }}
                >
                  <strong>Note:</strong> Industry, Sales Stage, Priority, Client
                  Pain Points, Motive Summary, Recommended Actions and Reminder
                  Status will be fetched automatically from the selected lead
                  and its latest conversation analysis. No document upload is
                  required.
                </div>
              </div>

              <button type="submit" className="predict-btn" disabled={loading}>
                {loading
                  ? "Generating Prediction..."
                  : "Predict Lead Conversion"}
              </button>
            </form>
          </div>

          {/* Prediction Result */}
          <div className="result-sidebar">
            <div className="result-card">
              <h3>Prediction Result</h3>

              {predictionResult ? (
                <div
                  style={{
                    display: "flex",
                    flexDirection: "column",
                    gap: "18px",
                    padding: "10px 0",
                  }}
                >
                  {/* Conversion Probability */}
                  <div
                    style={{
                      textAlign: "center",
                      marginBottom: "8px",
                    }}
                  >
                    <div
                      style={{
                        fontSize: "42px",
                        fontWeight: "800",
                        color: "#0ea5e9",
                        margin: "10px 0",
                      }}
                    >
                      {formatProbability(
                        predictionResult.conversion_probability,
                      )}
                    </div>

                    <div
                      style={{
                        fontSize: "12px",
                        fontWeight: "600",
                        color: "#4b5563",
                        textTransform: "uppercase",
                      }}
                    >
                      Conversion Probability
                    </div>
                  </div>

                  {/* Prediction Details */}
                  <div
                    style={{
                      display: "grid",
                      gridTemplateColumns: "1fr 1fr",
                      gap: "10px",
                    }}
                  >
                    {/* <div
                      style={{
                        background: "#f3f4f6",
                        padding: "12px",
                        borderRadius: "8px",
                      }}
                    >
                      <div style={{ fontSize: "11px", color: "#6b7280" }}>
                        CONVERSION SCORE
                      </div>

                      <div
                        style={{
                          fontSize: "18px",
                          fontWeight: "700",
                          color: "#1f2937",
                          marginTop: "5px",
                        }}
                      >
                        {predictionResult.conversion_score ?? "N/A"}
                      </div>
                    </div> */}

                    <div
                      style={{
                        background: "#f3f4f6",
                        padding: "12px",
                        borderRadius: "8px",
                      }}
                    >
                      <div style={{ fontSize: "11px", color: "#6b7280" }}>
                        RISK CATEGORY
                      </div>

                      <div
                        style={{
                          fontSize: "18px",
                          fontWeight: "700",
                          color: "#1f2937",
                          marginTop: "5px",
                        }}
                      >
                        {predictionResult.risk_category || "N/A"}
                      </div>
                    </div>

                    <div
                      style={{
                        background: "#f3f4f6",
                        padding: "12px",
                        borderRadius: "8px",
                      }}
                    >
                      <div style={{ fontSize: "11px", color: "#6b7280" }}>
                        PREDICTED OUTCOME
                      </div>

                      <div
                        style={{
                          fontSize: "14px",
                          fontWeight: "700",
                          color: "#1f2937",
                          marginTop: "5px",
                        }}
                      >
                        {predictionResult.predicted_outcome || "N/A"}
                      </div>
                    </div>

                    <div
                      style={{
                        background: "#f3f4f6",
                        padding: "12px",
                        borderRadius: "8px",
                      }}
                    >
                      <div style={{ fontSize: "11px", color: "#6b7280" }}>
                        CONVERSION RISK
                      </div>

                      <div
                        style={{
                          fontSize: "14px",
                          fontWeight: "700",
                          color: "#1f2937",
                          marginTop: "5px",
                        }}
                      >
                        {predictionResult.conversion_risk || "N/A"}
                      </div>
                    </div>
                  </div>

                  {/* CRM Status */}
                  {predictionResult.crm_conversion_status && (
                    <div
                      style={{
                        background: "#eff6ff",
                        padding: "12px",
                        borderRadius: "8px",
                        fontSize: "13px",
                        color: "#1e40af",
                      }}
                    >
                      <strong>CRM Conversion Status:</strong>{" "}
                      {predictionResult.crm_conversion_status}
                    </div>
                  )}

                  {/* Latest Motive Summaries
                  <div
                    style={{
                      background: "#f0f9ff",
                      border: "1px solid #bae6fd",
                      padding: "14px",
                      borderRadius: "8px",
                    }}
                  >
                    <h2
                      style={{
                        fontSize: "13px",
                        fontWeight: "700",
                        color: "#0b791e",
                        marginBottom: "10px",
                      }}
                    >
                      🧠 MOTIVE SUMMARY HISTORY
                    </h2>

                    {predictionResult.latest_motive_summaries?.length > 0 ? (
                      predictionResult.latest_motive_summaries.map(
                        (item, index) => (
                          <div
                            key={index}
                            style={{
                              background: "#ffffff",
                              padding: "12px",
                              borderRadius: "6px",
                              marginBottom: "8px",
                              fontSize: "13px",
                              color: "#374151",
                              lineHeight: "1.6",
                            }}
                          >
                            <strong>Summary {index + 1}</strong>

                            <p style={{ margin: "5px 0 0" }}>
                              {typeof item === "string"
                                ? item
                                : item.motive_summary}
                            </p>

                            {item.createdAt && (
                              <small style={{ color: "#6b7280" }}>
                                {new Date(item.createdAt).toLocaleString()}
                              </small>
                            )}
                          </div>
                        ),
                      )
                    ) : (
                      <p style={{ fontSize: "13px", color: "#6b7280" }}>
                        No motive summary available for this lead.
                      </p>
                    )}
                  </div> */}
                </div>
              ) : (
                <div className="result-placeholder">
                  <div style={{ fontSize: "48px", marginBottom: "16px" }}>
                    📊
                  </div>

                  <p>
                    Enter an existing Lead ID, optional client budget and
                    meeting count. Your conversion prediction and
                    recommendations will appear here.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};

export default LeadConversion;
