import React, { useState, useMemo } from "react";
import "./LeadGeneration.css";
import DashboardLayout from "../../DashboardComponents/DashboardLayout";
import { crmService } from "../../../services/crmService";
import {
  FaSearch,
  FaFilter,
  FaDownload,
  FaSyncAlt,
  FaSpinner,
  FaRocket,
  FaRegLightbulb,
} from "react-icons/fa";

const LeadGeneration = () => {
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [leads, setLeads] = useState([]);
  const [websiteFilter, setWebsiteFilter] = useState("All");
  const [formData, setFormData] = useState({
    query: "",
    maxResults: 10,
    industry: "",
    location: "",
    quality: "All",
  });
  const [selectedLeads, setSelectedLeads] = useState([]);

  const mockLeadsData = [
    {
      id: 1,
      name: "Chennai Dental Care",
      industry: "Healthcare",
      websiteStatus: "No Website",
      email: "contact@chennaidental.com",
      phone: "+91 98450 12345",
      score: 85,
      type: "Hot",
    },
    {
      id: 2,
      name: "SkyTech Solutions",
      industry: "Technology",
      websiteStatus: "Weak Website",
      email: "info@skytech.in",
      phone: "+91 99620 54321",
      score: 65,
      type: "Warm",
    },
    {
      id: 3,
      name: "Green Leaf Restaurant",
      industry: "Restaurants",
      websiteStatus: "No Website",
      email: "hello@greenleaf.com",
      phone: "+91 44 2433 1122",
      score: 45,
      type: "Cold",
    },
    {
      id: 4,
      name: "Elite Education Hub",
      industry: "Education",
      websiteStatus: "Active Website",
      email: "admin@eliteedu.org",
      phone: "+91 98840 98765",
      score: 72,
      type: "Warm",
    },
    {
      id: 5,
      name: "Modern Retail Mart",
      industry: "Retail",
      websiteStatus: "Weak Website",
      email: "support@modernretail.com",
      phone: "+91 97900 11223",
      score: 91,
      type: "Hot",
    },
  ];
  const handleSelectAll = () => {
    // agar already sab selected hain to unselect
    if (selectedLeads.length === filteredLeads.length) {
      setSelectedLeads([]);
    }

    // warna sab select
    else {
      setSelectedLeads(filteredLeads);
    }
  };
  const handleInputChange = (e) => {
    const { id, value } = e.target;
    setFormData((prev) => ({ ...prev, [id]: value }));
  };
  const handleSelectLead = (lead) => {
    setSelectedLeads((prev) => {
      const exists = prev.find((item) => item.id === lead.id);

      if (exists) {
        return prev.filter((item) => item.id !== lead.id);
      } else {
        return [...prev, lead];
      }
    });
  };

  /**
   * Saves selected lead prospects sequentially into the MongoDB CRM database.
   *
   * DESIGN DECISIONS & ROBUSTIFICATIONS:
   * 1. Email Validations: Mongoose doesn't mark email as required, but the backend controller
   *    checks if the email already exists in the database. Scraped records frequently contain
   *    "No Email Found" or "Unknown". If multiple entries get mapped to the same fallback
   *    email, the backend throws a "Lead with this email already exists" error.
   *    -> RESOLUTION: We inspect the email, and if it's missing/invalid, we dynamically generate
   *       a completely unique mock email utilizing a randomized token so database writes never fail.
   *
   * 2. Phone Validations: Mongoose enforces required validation on phone. SerpAPI scraper often returns
   *    "No Phone Found" or "Unknown".
   *    -> RESOLUTION: We normalize empty/unknown phone numbers to a safe standard "1234567890" fallback
   *       and strip all blank spaces to pass Mongoose regex validations.
   *
   * 3. Priority Alignment: Map visual lead temperature type ("Hot", "Warm", "Cold") to the priority
   *    enum value matching the model constraints.
   */
 
const handleSaveLeads = async () => {
  const leadsToSave = selectedLeads;

  if (selectedLeads.length === 0) {
    alert("Please select at least one lead from the table to save.");
    return;
  }

  try {
    setLoading(true);
    let successCount = 0;

    for (const lead of leadsToSave) {
      const hasValidEmail =
        lead.email &&
        lead.email !== "No Email Found" &&
        lead.email !== "Unknown" &&
        lead.email.includes("@");

      const hasValidPhone =
        lead.phone &&
        lead.phone !== "No Phone Found" &&
        lead.phone !== "Unknown" &&
        /\d/.test(lead.phone);

      let matchedPriority = "Warm";

      if (lead.type) {
        const upperType = lead.type.toUpperCase();

        if (upperType === "HOT") {
          matchedPriority = "Hot";
        } else if (upperType === "WARM") {
          matchedPriority = "Warm";
        } else if (upperType === "COLD") {
          matchedPriority = "Cold";
        }
      }

      const payload = {
        "Lead Name": lead.name || "Unnamed Scraped Business",
        Website: lead.website || "",
        "Website Available":
          lead.websiteStatus === "Active Website" ? "Yes" : "No",
        Phone: hasValidPhone ? lead.phone.replace(/\s/g, "") : "",
        Email: hasValidEmail ? lead.email : "",
        Source: "AI",
        Location: lead.location || formData.location,
        Industry: lead.industry || formData.industry,
      };

      if (hasValidEmail) {
        payload.email = lead.email;
      } else {
        const cleanName = (lead.name || "scraped_lead")
          .toLowerCase()
          .replace(/[^a-z0-9]/g, "");

        const uniqueSuffix = Math.random().toString(36).substring(2, 7);
        payload.email = `${cleanName}_${uniqueSuffix}@example.com`;
      }

      // STEP E: Save API call with detailed logging
      console.log("1. BEFORE SAVE API");
      console.log("SAVE API REQUEST PAYLOAD:", payload);

      try {
        const saveResponse = await crmService.leads.create(payload);

        console.log("2. SAVE API SUCCESS:", saveResponse);
        console.log("SAVE API RESPONSE DATA:", saveResponse?.data);

        successCount++;
      } catch (saveError) {
        console.error("3. SAVE API FAILED:", saveError);
        console.error("SAVE ERROR RESPONSE:", saveError.response?.data);
        console.error("SAVE ERROR STATUS:", saveError.response?.status);

        throw saveError;
      }
    }

    console.log("TOTAL SUCCESSFULLY SAVED LEADS:", successCount);

    alert(`Successfully saved ${successCount} leads into CRM database!`);

    setSelectedLeads([]);

  } catch (error) {
    console.error("Error saving leads:", error);

    alert(
      error.response?.data?.message ||
        error.message ||
        "Failed to save leads to database."
    );
  } finally {
    setLoading(false);
  }
};


  /**
   * Generates and downloads a CSV spreadsheet of currently selected lead cards.
   * Checks for zero selection and triggers alert constraint validation.
   */
  const handleExportCSV = () => {
    // Validation: Show alert if no lead checkboxes are selected
    if (selectedLeads.length === 0) {
      alert("Please select at least one lead to download as CSV.");
      return;
    }

    // Set up CSV column headers matching the UI grid
    const headers = [
      "BUSINESS NAME",
      "INDUSTRY",
      "WEBSITE STATUS",
      "EMAIL",
      "PHONE",
      "LEAD SCORE",
      "LEAD TYPE",
    ];

    // Format cells by escaping quotes to conform to standard RFC CSV specifications
    const rows = selectedLeads.map((lead) => [
      `"${(lead.name || "").replace(/"/g, '""')}"`,
      `"${(lead.industry || "").replace(/"/g, '""')}"`,
      `"${(lead.websiteStatus || "").replace(/"/g, '""')}"`,
      `"${(lead.email || "").replace(/"/g, '""')}"`,
      `"${(lead.phone || "").replace(/"/g, '""')}"`,
      lead.score || 0,
      `"${(lead.type || "").replace(/"/g, '""')}"`,
    ]);

    // Join cells with commas and rows with carriage returns/line feeds
    const csvContent = [
      headers.join(","),
      ...rows.map((e) => e.join(",")),
    ].join("\n");

    // Create downloadable file blob and trigger click event
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute(
      "download",
      `CRM_Scraped_Leads_${new Date().toISOString().slice(0, 10)}.csv`,
    );
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleGenerateLeads = async (e) => {
    e.preventDefault();

    if (!formData.location.trim()) {
      alert("Please enter a location.");
      return;
    }

    if (!formData.industry.trim()) {
      alert("Please select an industry.");
      return;
    }

    if (
      !Number.isInteger(Number(formData.maxResults)) ||
      Number(formData.maxResults) < 1 ||
      Number(formData.maxResults) > 100
    ) {
      alert("Please enter a number of leads between 1 and 100.");
      return;
    }

    setLoading(true);

    try {
      const response = await crmService.leadGeneration.generateLeads(
        formData.query.trim(),
        Number(formData.maxResults) || 10,
        false,
        formData.location.trim(),
        formData.industry.trim(),
      );
      console.log("AI API FULL RESPONSE:", response);
      console.log("AI API RESPONSE DATA:", response?.data);
      console.log("AI API RESPONSE KEYS:", Object.keys(response?.data || {}));

      // Support both the existing API wrapper and the Python response format.
      const payload =
        response?.data &&
        !Array.isArray(response.data) &&
        typeof response.data === "object"
          ? response.data
          : response;

      const rawLeads = Array.isArray(payload?.data)
        ? payload.data
        : Array.isArray(payload?.leads)
          ? payload.leads
          : [];

      if (rawLeads.length === 0) {
        setLeads([]);
        setSelectedLeads([]);

        alert(
          payload?.message ||
            "No new unique leads found. Try another location or industry.",
        );
        return;
      }

      const formatted = rawLeads.map((lead, index) => {
        const website = lead["Website"] || lead.website || "";
        const websiteAvailable = String(
          lead["Website Available"] ?? lead.website_present ?? "",
        )
          .toLowerCase()
          .trim();

        const rawScore =
          lead["Lead Score"] ?? lead.lead_score ?? lead.confidence_score;

        const parsedScore = Number(rawScore);
        const score = Number.isFinite(parsedScore)
          ? Math.max(0, Math.min(100, parsedScore))
          : 0;

        const rawPriority = String(
          lead["Priority"] ?? lead.lead_category ?? lead.lead_type ?? "",
        ).toLowerCase();

        const type = rawPriority.includes("hot")
          ? "Hot"
          : rawPriority.includes("warm")
            ? "Warm"
            : rawPriority.includes("cold")
              ? "Cold"
              : score >= 70
                ? "Hot"
                : score >= 40
                  ? "Warm"
                  : "Cold";

        return {
          id:
            lead._id ||
            `${lead["Lead Name"] || lead.business_name || "lead"}-${index}`,

          name:
            lead["Lead Name"] ||
            lead.business_name ||
            lead.name ||
            "Unknown Business",

          industry:
            lead["Industry"] || lead.industry || formData.industry || "General",

          websiteStatus:
            websiteAvailable === "yes" ||
            websiteAvailable === "true" ||
            (website &&
              websiteAvailable !== "no" &&
              websiteAvailable !== "false")
              ? "Active Website"
              : "No Website",

          website,

          email:
            lead["Email"] ||
            lead.email ||
            lead.contact_email ||
            "No Email Found",

          phone:
            lead["Phone"] ||
            lead.phone ||
            lead.contact_phone ||
            "No Phone Found",

          score,
          type,

          location: lead["Location"] || lead.location || formData.location,

          recommendedServices:
            lead["Recommended Services"] || lead.recommended_services || "N/A",

          lighthouseIssues:
            lead["Lighthouse Issues Summary"] ||
            lead.lighthouse_issues_summary ||
            "N/A",

          networkIssues:
            lead["Network Issues Summary"] ||
            lead.network_issues_summary ||
            "N/A",
        };
      });

      setLeads(formatted);
      setSelectedLeads([]);
    } catch (error) {
      console.error("AI Lead Generation Error:", error);

      setLeads([]);
      setSelectedLeads([]);

      alert(
        error.response?.data?.message ||
          error.message ||
          "Unable to generate leads. Please check that both AI and CRM backend services are running.",
      );
    } finally {
      setLoading(false);
    }
  };

  const handleRefreshLeads = async () => {
    if (loading) return;

    if (!formData.query.trim()) {
      alert("Please generate leads first or enter a search query.");
      return;
    }

    if (!formData.location.trim() || !formData.industry.trim()) {
      alert("Please enter both location and industry.");
      return;
    }

    // Purane leads ko tab tak rakhenge jab tak refresh request complete na ho
    await handleGenerateLeads({
      preventDefault: () => {},
    });
  };

  const loadSampleQuery = () => {
    setFormData({
      query: "Find businesses in Chennai without websites",
      maxResults: 15,
      industry: "Healthcare",
      location: "Chennai",
      quality: "All",
    });
  };

  const filteredLeads = useMemo(() => {
    return leads.filter((lead) => {
      // Search filter
      const search = searchQuery.toLowerCase().trim();

      const matchesSearch =
        (lead.name || "").toLowerCase().includes(search) ||
        (lead.industry || "").toLowerCase().includes(search) ||
        (lead.email || "").toLowerCase().includes(search) ||
        (lead.location || "").toLowerCase().includes(search);

      // Website filter
      const matchesWebsite =
        websiteFilter === "All" ||
        (websiteFilter === "With Website" &&
          lead.websiteStatus === "Active Website") ||
        (websiteFilter === "Without Website" &&
          lead.websiteStatus === "No Website") ||
        (websiteFilter === "Weak Website" &&
          lead.websiteStatus === "Weak Website");

      // Lead quality filter
      const matchesQuality =
        formData.quality === "All" || lead.type === formData.quality;

      return matchesSearch && matchesWebsite && matchesQuality;
    });
  }, [leads, searchQuery, websiteFilter, formData.quality]);

  const stats = useMemo(() => {
    const total = leads.length;
    const hot = leads.filter((l) => l.type === "Hot").length;
    const warm = leads.filter((l) => l.type === "Warm").length;
    const cold = leads.filter((l) => l.type === "Cold").length;
    return { total, hot, warm, cold };
  }, [leads]);

  return (
    <DashboardLayout>
      <div className="lead-generation-container">
        <div className="lead-generation-header">
          <h2>Lead Generation</h2>
          <p>
            Search and generate qualified business leads using AI-powered
            discovery.
          </p>
        </div>

        <div className="lead-generation-main-content">
          {/* LEFT CARD: Discovery Form */}
          <div className="discovery-form-card">
            <h3 className="card-title">Lead Discovery Query</h3>
            <span className="helper-text">
              <FaRegLightbulb
                style={{ marginRight: "6px", color: "#f59e0b" }}
              />
              Example: “Find businesses in Chennai without websites”
            </span>

            <form className="discovery-form" onSubmit={handleGenerateLeads}>
              {/* <div className="form-group">
                <label htmlFor="query">QUERY INPUT</label>
                <textarea 
                  id="query" 
                  rows="3"
                  placeholder="Give me details of businesses in Chennai that have no websites"
                  value={formData.query}
                  onChange={handleInputChange}
                  required
                ></textarea>
              </div> */}

              <div className="form-group">
                <label htmlFor="maxResults">MAX RESULTS</label>
                <input
                  type="number"
                  id="maxResults"
                  min="1"
                  max="100"
                  step="1"
                  value={formData.maxResults}
                  onChange={(e) => {
                    const value = e.target.value;

                    if (value === "") {
                      setFormData((prev) => ({ ...prev, maxResults: "" }));
                      return;
                    }

                    const number = Number(value);

                    if (
                      Number.isInteger(number) &&
                      number >= 1 &&
                      number <= 100
                    ) {
                      setFormData((prev) => ({ ...prev, maxResults: number }));
                    }
                  }}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="industry">INDUSTRY</label>
                <select
                  id="industry"
                  value={formData.industry}
                  onChange={handleInputChange}
                >
                  <option value="">Select Industry</option>
                  <option value="Healthcare">Healthcare</option>
                  <option value="Real Estate">Real Estate</option>
                  <option value="Restaurants">Restaurants</option>
                  <option value="Education">Education</option>
                  <option value="Retail">Retail</option>
                  <option value="Technology">Technology</option>
                  <option value="Finance">Finance</option>
                  <option value="Manufacturing">Manufacturing</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="location">LOCATION</label>
                <input
                  type="text"
                  id="location"
                  placeholder="Enter city or region"
                  value={formData.location}
                  onChange={handleInputChange}
                />
              </div>

              <div className="form-group">
                <label htmlFor="quality">LEAD QUALITY FILTER</label>
                <select
                  id="quality"
                  value={formData.quality}
                  onChange={handleInputChange}
                >
                  <option value="All">All</option>
                  <option value="Hot">Hot</option>
                  <option value="Warm">Warm</option>
                  <option value="Cold">Cold</option>
                </select>
              </div>

              <div className="button-group">
                <button
                  type="submit"
                  className="generate-btn"
                  disabled={loading}
                >
                  {loading ? (
                    <>
                      <FaSpinner className="spinner" />
                      Generating...
                    </>
                  ) : (
                    <>
                      <FaRocket />
                      Generate Qualified Leads
                    </>
                  )}
                </button>
                <button
                  type="button"
                  className="sample-btn"
                  onClick={loadSampleQuery}
                  disabled={loading}
                >
                  Load Sample Query
                </button>
              </div>
            </form>
          </div>

          {/* RIGHT CARD: Leads Summary */}
          <div className="leads-summary-card">
            {/* <h3 className="card-title">Qualified Leads Summary</h3>
            
            <div className="stats-grid">
              <div className="stat-item">
                <span className="stat-value">{stats.total}</span>
                <span className="stat-label">Total Leads</span>
              </div>
              <div className="stat-item" style={{ borderLeft: '4px solid #ef4444' }}>
                <span className="stat-value" style={{ color: '#ef4444' }}>{stats.hot}</span>
                <span className="stat-label">Hot Leads</span>
              </div>
              <div className="stat-item" style={{ borderLeft: '4px solid #f59e0b' }}>
                <span className="stat-value" style={{ color: '#f59e0b' }}>{stats.warm}</span>
                <span className="stat-label">Warm Leads</span>
              </div>
              <div className="stat-item" style={{ borderLeft: '4px solid #3b82f6' }}>
                <span className="stat-value" style={{ color: '#3b82f6' }}>{stats.cold}</span>
                <span className="stat-label">Cold Leads</span>
              </div>
            </div> */}

            <div className="table-area">
              <div className="table-controls">
                <div className="search-box">
                  <FaSearch className="search-icon" />
                  <input
                    type="text"
                    placeholder="Search leads..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                </div>
                <div className="action-buttons">
                  <select
                    className="website-filter-select"
                    value={websiteFilter}
                    onChange={(e) => setWebsiteFilter(e.target.value)}
                    title="Filter by website status"
                    aria-label="Filter by website status"
                  >
                    <option value="All">All Websites</option>
                    <option value="With Website">With Website</option>
                    <option value="Without Website">Without Website</option>
                    <option value="Weak Website">Weak Website</option>
                  </select>

                  <button
                    type="button"
                    className="icon-btn"
                    title="Refresh Leads"
                    onClick={handleRefreshLeads}
                    disabled={loading}
                  >
                    <FaSyncAlt className={loading ? "spinner" : ""} />
                  </button>

                  {/* WIRED BY PAIRING AI: Connected the export icon button to the CSV generation handler */}
                  {/* <button 
                    className="icon-btn" 
                    title="Export Selected CSV"
                    onClick={handleExportCSV}
                  >
                    <FaDownload />
                  </button> */}

                  {/* WIRED BY PAIRING AI: Connected the database disk icon to our schema-safe save routine */}
                  <button
                    className="icon-btn"
                    title="Save Selected Leads to DB"
                    onClick={handleSaveLeads}
                  >
                    💾
                  </button>
                </div>
              </div>

              <div className="leads-table-container">
                {leads.length > 0 ? (
                  <table className="leads-table">
                    <thead>
                      <tr>
                        <th>BUSINESS NAME</th>
                        <th>INDUSTRY</th>
                        <th>WEBSITE STATUS</th>
                        <th>EMAIL</th>
                        <th>PHONE</th>
                        <th>
                          <div
                            style={{
                              display: "flex",
                              alignItems: "center",
                              gap: "6px",
                              justifyContent: "center",
                            }}
                          >
                            <input
                              type="checkbox"
                              checked={
                                filteredLeads.length > 0 &&
                                filteredLeads.every((lead) =>
                                  selectedLeads.some(
                                    (item) => item.id === lead.id,
                                  ),
                                )
                              }
                              onChange={handleSelectAll}
                            />
                            SELECT
                          </div>
                        </th>
                      </tr>
                    </thead>

                    <tbody>
                      {filteredLeads.map((lead) => (
                        <tr key={lead.id}>
                          <td style={{ fontWeight: "600" }}>{lead.name}</td>

                          <td>{lead.industry}</td>

                          <td>
                            <span
                              className={`status-tag status-${
                                lead.websiteStatus.toLowerCase().split(" ")[0]
                              }`}
                            >
                              {lead.websiteStatus}
                            </span>
                          </td>

                          <td>{lead.email}</td>

                          <td>{lead.phone}</td>

                          <td>
                            <input
                              type="checkbox"
                              checked={selectedLeads.some(
                                (item) => item.id === lead.id,
                              )}
                              onChange={() => handleSelectLead(lead)}
                            />
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                ) : (
                  <div className="empty-state">
                    <div className="empty-icon">🔍</div>
                    <p>
                      No leads generated yet. Submit a search query to generate
                      CRM-ready lead intelligence.
                    </p>
                  </div>
                )}
              </div>

              {filteredLeads.length > 0 && (
                <div className="pagination">
                  <span>
                    Showing 1 to {filteredLeads.length} of{" "}
                    {filteredLeads.length} entries
                  </span>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};

export default LeadGeneration;
