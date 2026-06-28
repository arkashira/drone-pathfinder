# breakeven.md

## Unit Economics & Break-even Analysis

### Cost per Active User
- **Compute Costs**: $0.15 per hour per drone for processing navigation algorithms.
- **Storage Costs**: $0.02 per GB per month for storing flight data and maps.
- **Bandwidth Costs**: $0.01 per GB for data transfer per month.

Assuming an average drone operates for 10 hours a month and uses 5 GB of data:
- **Compute Cost**: 10 hours * $0.15 = $1.50
- **Storage Cost**: 5 GB * $0.02 = $0.10
- **Bandwidth Cost**: 5 GB * $0.01 = $0.05

**Total Cost per Active User**:  
$1.50 (Compute) + $0.10 (Storage) + $0.05 (Bandwidth) = **$1.65**

### Pricing Tiers
| Tier            | Price ($/mo) | Features                                             |
|------------------|--------------|------------------------------------------------------|
| Basic            | $10          | GPS-independent navigation, basic analytics          |
| Pro              | $25          | All Basic features + real-time updates, flight logs  |
| Enterprise       | $50          | All Pro features + advanced analytics, API access    |

### Customer Acquisition Cost (CAC) Range
- **CAC Estimate**: $50 - $100 per user
  - Marketing spend, sales efforts, and onboarding costs contribute to this range.

### Lifetime Value (LTV) Estimate
Assuming an average user stays for 24 months and chooses the Pro tier:
- **Monthly Revenue from Pro Tier**: $25
- **LTV Calculation**: $25 * 24 months = **$600**

### Break-even Users Count
To find the break-even point:
- **Fixed Costs**: $5,000 (monthly operational costs including salaries, marketing, etc.)
- **Contribution Margin per User**: Price - Cost per Active User

Using the Pro tier:
- Contribution Margin = $25 (Price) - $1.65 (Cost) = $23.35

**Break-even Users Count**:  
$5,000 (Fixed Costs) / $23.35 (Contribution Margin) ≈ **214 users**

### Path to $10K MRR
To achieve $10,000 MRR:
- **Required Monthly Revenue**: $10,000
- **Users Needed for Each Tier**:
  - **Basic Tier**: $10,000 / $10 = **1,000 users**
  - **Pro Tier**: $10,000 / $25 = **400 users**
  - **Enterprise Tier**: $10,000 / $50 = **200 users**

**Recommended Path**:  
Focus on the Pro tier with **400 users** to reach $10K MRR, balancing features and user acquisition effectively.