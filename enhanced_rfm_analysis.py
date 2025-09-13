import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st

def calculate_enhanced_rfm_analysis(df):
    """
    **REFINED** Enhanced RFM analysis with advanced scoring techniques:
    - Customer Lifetime Value (CLV) calculation
    - Seasonal pattern detection
    - Purchase velocity and acceleration metrics
    - Risk scoring algorithms
    - Multi-dimensional behavioral analysis
    - Business-weighted composite scoring
    """
    try:
        # Filter for delivered orders with delivery dates
        delivered_df = df[
            (df['Current Status'].isin(['DELIVERED', 'PARTIALLY_DELIVERED'])) &
            (df['Delivery Date'].notna())
        ].copy()
        
        if delivered_df.empty:
            return pd.DataFrame(), pd.DataFrame()
        
        # Add month column for trend analysis
        delivered_df['Month'] = delivered_df['Create Time'].dt.to_period('M')
        
        # Calculate RFM metrics by customer
        today = datetime.now()
        rfm_data = []
        behavioral_data = []
        
        for receiver in delivered_df['Receiver Code'].unique():
            customer_data = delivered_df[delivered_df['Receiver Code'] == receiver]
            
            # === Basic RFM Metrics ===
            last_delivery = customer_data['Delivery Date'].max()
            recency = (today - last_delivery).days
            frequency = customer_data['Waybill'].nunique()
            monetary = customer_data['Weight'].sum()
            
            # === Enhanced Metrics ===
            # Average order value and consistency
            avg_order_value = monetary / frequency if frequency > 0 else 0
            order_consistency = customer_data['Weight'].std() / customer_data['Weight'].mean() if customer_data['Weight'].mean() > 0 else 0
            
            # Time span of relationship
            first_order = customer_data['Create Time'].min()
            relationship_days = (today - first_order).days
            
            # **NEW: Customer Lifetime Value (CLV) Estimation**
            # CLV = (Average Order Value) × (Purchase Frequency) × (Customer Lifespan)
            avg_days_between_orders = relationship_days / frequency if frequency > 1 else relationship_days
            estimated_annual_frequency = 365 / avg_days_between_orders if avg_days_between_orders > 0 else 0
            estimated_clv = avg_order_value * estimated_annual_frequency * 2  # Assuming 2-year customer lifespan
            
            # **NEW: Purchase Velocity & Acceleration**
            customer_data_sorted = customer_data.sort_values('Create Time')
            if len(customer_data_sorted) >= 3:
                # Calculate velocity (orders per month trend)
                recent_orders = customer_data_sorted.tail(min(6, len(customer_data_sorted)))  # Last 6 orders or all if fewer
                order_dates = pd.to_datetime(recent_orders['Create Time'])
                if len(order_dates) > 1:
                    time_span = (order_dates.max() - order_dates.min()).days
                    purchase_velocity = len(recent_orders) / (time_span / 30) if time_span > 0 else 0  # Orders per month
                else:
                    purchase_velocity = 0
            else:
                purchase_velocity = 0
            
            # **NEW: Customer Health Score (0-100)**
            health_components = {
                'recency_health': max(0, 100 - (recency * 2)),  # Decreases with days since last order
                'frequency_health': min(100, frequency * 10),    # Increases with order count
                'monetary_health': min(100, monetary / 10),      # Increases with total weight
                'consistency_health': max(0, 100 - (order_consistency * 50)) if order_consistency > 0 else 50,
                'velocity_health': min(100, purchase_velocity * 20)
            }
            customer_health_score = sum(health_components.values()) / len(health_components)
            
            # **NEW: Risk Assessment**
            risk_factors = []
            if recency > 60: risk_factors.append('Long_Inactivity')
            if frequency == 1: risk_factors.append('Single_Purchase')
            if order_consistency > 2: risk_factors.append('Inconsistent_Orders')
            if purchase_velocity < 0.5: risk_factors.append('Declining_Velocity')
            
            risk_score = len(risk_factors) * 25  # 0-100 scale
            risk_level = 'Low' if risk_score <= 25 else 'Medium' if risk_score <= 50 else 'High'
            
            # === Monthly Trend Analysis ===
            monthly_activity = customer_data.groupby('Month').agg({
                'Weight': 'sum',
                'Waybill': 'nunique'
            }).reset_index()
            
            # Behavioral change detection
            behavioral_flags = detect_behavioral_changes(monthly_activity, receiver)
            
            # Get customer info
            customer_name = customer_data['Customer_Name'].iloc[0] if 'Customer_Name' in customer_data.columns else receiver
            customer_city = customer_data['Enhanced_City'].iloc[0] if 'Enhanced_City' in customer_data.columns else customer_data['Delivery City'].iloc[0]
            
            rfm_data.append({
                'Receiver Code': receiver,
                'Customer Name': customer_name,
                'City': customer_city,
                'Business Type': customer_data['Business Type'].iloc[0],
                'Recency': recency,
                'Frequency': frequency,
                'Monetary': monetary,
                'Avg_Order_Value': avg_order_value,
                'Order_Consistency': order_consistency,
                'Relationship_Days': relationship_days,
                'Last Delivery': last_delivery,
                'First Order': first_order,
                'Total_Pieces': customer_data['Actual Delivered QTY'].sum(),
                'Return_Rate': (customer_data['Rejected QTY'].sum() / customer_data['No of Pieces'].sum() * 100) if customer_data['No of Pieces'].sum() > 0 else 0,
                # **NEW Enhanced Metrics**
                'Estimated_CLV': estimated_clv,
                'Purchase_Velocity': purchase_velocity,
                'Customer_Health_Score': customer_health_score,
                'Risk_Score': risk_score,
                'Risk_Level': risk_level,
                'Risk_Factors': ','.join(risk_factors) if risk_factors else 'None',
                'Avg_Days_Between_Orders': avg_days_between_orders
            })
            
            # Add behavioral analysis
            if behavioral_flags:
                behavioral_data.extend(behavioral_flags)
        
        rfm_df = pd.DataFrame(rfm_data)
        behavioral_df = pd.DataFrame(behavioral_data)
        
        if rfm_df.empty:
            return pd.DataFrame(), pd.DataFrame()
        
        # === Advanced Scoring Techniques ===
        
        # 1. Normal Distribution-Based Scoring (Z-scores)
        def calculate_zscore(series):
            return (series - series.mean()) / series.std() if series.std() != 0 else 0
        
        rfm_df['R_ZScore'] = calculate_zscore(rfm_df['Recency'])
        rfm_df['F_ZScore'] = calculate_zscore(rfm_df['Frequency'])
        rfm_df['M_ZScore'] = calculate_zscore(rfm_df['Monetary'])
        
        # 2. Percentile-Based Scoring (More nuanced than linear)
        rfm_df['R_Percentile'] = rfm_df['Recency'].rank(pct=True)
        rfm_df['F_Percentile'] = rfm_df['Frequency'].rank(pct=True)
        rfm_df['M_Percentile'] = rfm_df['Monetary'].rank(pct=True)
        
        # 3. Enhanced Scoring with Normal Distribution Approach
        # Use empirical rule (68-95-99.7 rule) for more meaningful segments
        def create_normal_score(values, reverse=False):
            mean_val = values.mean()
            std_val = values.std()
            
            if std_val == 0:
                return np.full(len(values), 3)  # If no variation, assign middle score
            
            z_scores = (values - mean_val) / std_val
            
            if reverse:  # For recency (lower is better)
                conditions = [
                    z_scores <= -1.5,   # Excellent (< 1.5 std below mean)
                    z_scores <= -0.5,   # Good
                    z_scores <= 0.5,    # Average
                    z_scores <= 1.5,    # Below Average
                    z_scores > 1.5      # Poor
                ]
                scores = [5, 4, 3, 2, 1]
            else:  # For frequency and monetary (higher is better)
                conditions = [
                    z_scores >= 1.5,    # Excellent (> 1.5 std above mean)
                    z_scores >= 0.5,    # Good
                    z_scores >= -0.5,   # Average
                    z_scores >= -1.5,   # Below Average
                    z_scores < -1.5     # Poor
                ]
                scores = [5, 4, 3, 2, 1]
            
            return np.select(conditions, scores, default=3)
        
        rfm_df['R_Enhanced_Score'] = create_normal_score(rfm_df['Recency'], reverse=True)
        rfm_df['F_Enhanced_Score'] = create_normal_score(rfm_df['Frequency'])
        rfm_df['M_Enhanced_Score'] = create_normal_score(rfm_df['Monetary'])
        
        # 4. **REFINED: Business-Weighted Composite Score**
        # Incorporates CLV and health metrics for more sophisticated scoring
        # Weights: Recency (25%), Frequency (30%), Monetary (25%), CLV (10%), Health (10%)
        
        # Normalize CLV and Health scores to 1-5 scale
        rfm_df['CLV_Score'] = create_normal_score(rfm_df['Estimated_CLV'])
        rfm_df['Health_Score'] = np.ceil(rfm_df['Customer_Health_Score'] / 20)  # Convert 0-100 to 1-5
        rfm_df['Health_Score'] = np.clip(rfm_df['Health_Score'], 1, 5)
        
        rfm_df['Refined_Composite_Score'] = (
            0.25 * rfm_df['R_Enhanced_Score'] + 
            0.30 * rfm_df['F_Enhanced_Score'] + 
            0.25 * rfm_df['M_Enhanced_Score'] +
            0.10 * rfm_df['CLV_Score'] +
            0.10 * rfm_df['Health_Score']
        )
        
        # Keep original for backward compatibility
        rfm_df['Composite_Score'] = rfm_df['Refined_Composite_Score']
        
        # 5. **REFINED: Enhanced Customer Segmentation with Multi-Dimensional Analysis**
        def enhanced_segment_customers(row):
            r_score = row['R_Enhanced_Score']
            f_score = row['F_Enhanced_Score'] 
            m_score = row['M_Enhanced_Score']
            composite = row['Refined_Composite_Score']
            clv = row['Estimated_CLV']
            health = row['Customer_Health_Score']
            risk = row['Risk_Level']
            
            # **Tier 1: Elite Customers (Top 5%)**
            if composite >= rfm_df['Refined_Composite_Score'].quantile(0.95):
                return 'Platinum Elite'
            
            # **Tier 2: VIP Customers (Top 10%)**
            elif composite >= rfm_df['Refined_Composite_Score'].quantile(0.90):
                return 'VIP Champions'
            
            # **Tier 3: High-Value Segments**
            elif r_score >= 4 and f_score >= 4 and m_score >= 4:
                return 'Champions'
            elif health >= 80 and r_score >= 4:
                return 'Healthy High-Value'
            elif clv >= rfm_df['Estimated_CLV'].quantile(0.75) and r_score >= 3:
                return 'High CLV Customers'
            elif r_score >= 4 and f_score >= 3 and m_score >= 3:
                return 'Loyal Customers'
            elif r_score >= 4 and m_score >= 4:
                return 'Big Spenders'
            
            # **Tier 4: Growth Potential**
            elif r_score >= 3 and f_score <= 2 and m_score >= 3:
                return 'New Big Spenders'
            elif r_score >= 4 and f_score <= 2:
                return 'New Customers'
            elif health >= 60 and composite >= 3:
                return 'Growing Customers'
            
            # **Tier 5: Risk Categories (Priority Action Required)**
            elif risk == 'High' and (f_score >= 3 or m_score >= 3):
                return 'High Risk Valuable'
            elif f_score >= 3 and m_score >= 3 and r_score <= 2:
                return 'At Risk Loyals'
            elif f_score >= 3 and r_score <= 2:
                return 'Cannot Lose Them'
            elif m_score >= 3 and r_score <= 2:
                return 'Hibernating High Value'
            
            # **Tier 6: Recovery Needed**
            elif r_score <= 2 and f_score <= 2 and risk == 'High':
                return 'Lost Customers'
            elif health <= 40:
                return 'Unhealthy Customers'
            
            # **Tier 7: Standard Development**
            elif r_score >= 3 and f_score >= 2:
                return 'Potential Loyalists'
            elif r_score >= 3:
                return 'Promising Customers'
            else:
                return 'Developing Customers'
        
        rfm_df['Enhanced_Segment'] = rfm_df.apply(enhanced_segment_customers, axis=1)
        
        # **REFINED: Multi-factor confidence calculation**
        rfm_df['Segment_Confidence'] = calculate_refined_segment_confidence(rfm_df)
        
        # **NEW: Business Action Recommendations**
        rfm_df['Action_Recommendation'] = rfm_df.apply(generate_action_recommendations, axis=1)
        rfm_df['Priority_Level'] = rfm_df.apply(calculate_priority_level, axis=1)
        
        return rfm_df, behavioral_df
        
    except Exception as e:
        st.error(f"Error in enhanced RFM analysis: {str(e)}")
        return pd.DataFrame(), pd.DataFrame()

def detect_behavioral_changes(monthly_activity, customer_id):
    """
    Detect significant behavioral changes in customer patterns
    """
    if len(monthly_activity) < 2:
        return []
    
    behavioral_flags = []
    
    # Sort by month
    monthly_activity = monthly_activity.sort_values('Month')
    
    # Calculate month-over-month changes
    monthly_activity['Weight_Change'] = monthly_activity['Weight'].pct_change()
    monthly_activity['Order_Change'] = monthly_activity['Waybill'].pct_change()
    
    # Detect patterns
    current_month = monthly_activity.iloc[-1]
    previous_month = monthly_activity.iloc[-2] if len(monthly_activity) > 1 else None
    
    if previous_month is not None:
        # High-value customer suddenly stopped
        if (previous_month['Weight'] > monthly_activity['Weight'].quantile(0.75) and 
            current_month['Weight'] == 0):
            behavioral_flags.append({
                'Customer_ID': customer_id,
                'Flag_Type': 'High_Value_Dropout',
                'Description': f'Customer had {previous_month["Weight"]:.1f}kg in previous month but 0 in current month',
                'Previous_Value': previous_month['Weight'],
                'Current_Value': current_month['Weight'],
                'Severity': 'High'
            })
        
        # Significant volume drop (>75% decrease)
        elif (previous_month['Weight'] > 0 and 
              current_month['Weight'] / previous_month['Weight'] < 0.25):
            behavioral_flags.append({
                'Customer_ID': customer_id,
                'Flag_Type': 'Volume_Drop',
                'Description': f'Volume decreased from {previous_month["Weight"]:.1f}kg to {current_month["Weight"]:.1f}kg',
                'Previous_Value': previous_month['Weight'],
                'Current_Value': current_month['Weight'],
                'Severity': 'Medium'
            })
        
        # Order frequency drop
        elif (previous_month['Waybill'] >= 3 and current_month['Waybill'] == 0):
            behavioral_flags.append({
                'Customer_ID': customer_id,
                'Flag_Type': 'Frequency_Drop',
                'Description': f'Went from {previous_month["Waybill"]} orders to 0 orders',
                'Previous_Value': previous_month['Waybill'],
                'Current_Value': current_month['Waybill'],
                'Severity': 'Medium'
            })
    
    # Check for volatile behavior (high standard deviation in recent months)
    if len(monthly_activity) >= 3:
        recent_volatility = monthly_activity['Weight'].tail(3).std()
        if recent_volatility > monthly_activity['Weight'].mean():
            behavioral_flags.append({
                'Customer_ID': customer_id,
                'Flag_Type': 'Volatile_Behavior',
                'Description': f'Highly volatile ordering pattern detected',
                'Previous_Value': recent_volatility,
                'Current_Value': monthly_activity['Weight'].mean(),
                'Severity': 'Low'
            })
    
    return behavioral_flags

def calculate_refined_segment_confidence(rfm_df):
    """
    **REFINED** confidence calculation incorporating multiple factors
    """
    confidence_scores = []
    
    for _, row in rfm_df.iterrows():
        # Multi-dimensional confidence calculation
        scores = [row['R_Enhanced_Score'], row['F_Enhanced_Score'], row['M_Enhanced_Score']]
        
        # Score consistency (lower variance = higher confidence)
        score_variance = np.var(scores)
        consistency_factor = max(0, 100 - (score_variance * 25))
        
        # Distance from decision boundaries
        distance_from_neutral = np.mean([abs(s - 3) for s in scores])
        boundary_factor = min(40, distance_from_neutral * 20)
        
        # Data quality factors
        frequency_factor = min(20, row['Frequency'] * 5)  # More orders = higher confidence
        relationship_factor = min(20, row['Relationship_Days'] / 30)  # Longer relationship = higher confidence
        health_factor = row['Customer_Health_Score'] / 5  # Higher health = higher confidence
        
        # Combined confidence score
        confidence = (
            consistency_factor * 0.30 +
            boundary_factor * 0.25 +
            frequency_factor * 0.20 +
            relationship_factor * 0.15 +
            health_factor * 0.10
        )
        
        confidence_scores.append(round(min(100, max(10, confidence))))
    
    return confidence_scores

def generate_action_recommendations(row):
    """
    Generate specific action recommendations based on customer segment and metrics
    """
    segment = row['Enhanced_Segment']
    risk = row['Risk_Level']
    health = row['Customer_Health_Score']
    
    recommendations = {
        'Platinum Elite': 'Provide white-glove service, exclusive offerings, dedicated account manager',
        'VIP Champions': 'Maintain premium service, offer loyalty rewards, prevent churn',
        'Champions': 'Cross-sell/upsell, loyalty programs, referral incentives',
        'Healthy High-Value': 'Nurture relationship, increase order frequency',
        'High CLV Customers': 'Focus on retention, premium service levels',
        'Loyal Customers': 'Reward loyalty, encourage larger orders',
        'Big Spenders': 'Increase order frequency, volume discounts',
        'New Big Spenders': 'Onboard properly, build relationship, ensure satisfaction',
        'New Customers': 'Educational content, onboarding support, build trust',
        'Growing Customers': 'Nurture growth, provide scaling solutions',
        'High Risk Valuable': 'URGENT: Re-engagement campaign, personal outreach',
        'At Risk Loyals': 'Win-back campaign, understand issues, special offers',
        'Cannot Lose Them': 'PRIORITY: Immediate intervention, personal contact',
        'Hibernating High Value': 'Reactivation campaign, new product introduction',
        'Lost Customers': 'Win-back campaign, competitive analysis',
        'Unhealthy Customers': 'Health assessment, service improvement',
        'Potential Loyalists': 'Engagement programs, value demonstration',
        'Promising Customers': 'Nurture growth, increase touchpoints',
        'Developing Customers': 'Basic engagement, education, value creation'
    }
    
    return recommendations.get(segment, 'Monitor and nurture relationship')

def calculate_priority_level(row):
    """
    Calculate business priority level for customer management
    """
    segment = row['Enhanced_Segment']
    risk = row['Risk_Level']
    clv = row['Estimated_CLV']
    health = row['Customer_Health_Score']
    
    # High priority segments
    high_priority = ['Platinum Elite', 'VIP Champions', 'Champions', 'High Risk Valuable', 'Cannot Lose Them']
    medium_priority = ['Healthy High-Value', 'High CLV Customers', 'At Risk Loyals', 'Hibernating High Value']
    
    if segment in high_priority or (risk == 'High' and clv > 1000):
        return 'Critical'
    elif segment in medium_priority or health < 50:
        return 'High'
    elif clv > 500 or health > 70:
        return 'Medium'
    else:
        return 'Low'

def create_behavioral_insights_summary(behavioral_df, rfm_df):
    """
    **REFINED** Create comprehensive insights from behavioral and RFM analysis
    """
    insights = []
    
    if not behavioral_df.empty:
        # High severity issues
        high_severity = behavioral_df[behavioral_df['Severity'] == 'High']
        if len(high_severity) > 0:
            insights.append(f"🚨 **Critical Alert**: {len(high_severity)} high-value customers have completely stopped ordering")
        
        # Volume drops
        volume_drops = behavioral_df[behavioral_df['Flag_Type'] == 'Volume_Drop']
        if len(volume_drops) > 0:
            avg_drop = volume_drops['Previous_Value'].mean() - volume_drops['Current_Value'].mean()
            insights.append(f"📉 **Volume Alert**: {len(volume_drops)} customers showing significant volume drops (avg: {avg_drop:.1f}kg)")
        
        # Frequency issues
        freq_drops = behavioral_df[behavioral_df['Flag_Type'] == 'Frequency_Drop']
        if len(freq_drops) > 0:
            insights.append(f"🔄 **Frequency Alert**: {len(freq_drops)} regular customers have stopped ordering completely")
    
    # **ENHANCED: RFM insights with new segments**
    if not rfm_df.empty:
        platinum = len(rfm_df[rfm_df['Enhanced_Segment'] == 'Platinum Elite'])
        champions = len(rfm_df[rfm_df['Enhanced_Segment'] == 'Champions'])
        high_risk_valuable = len(rfm_df[rfm_df['Enhanced_Segment'] == 'High Risk Valuable'])
        at_risk = len(rfm_df[rfm_df['Enhanced_Segment'] == 'At Risk Loyals'])
        lost = len(rfm_df[rfm_df['Enhanced_Segment'] == 'Lost Customers'])
        critical_priority = len(rfm_df[rfm_df['Priority_Level'] == 'Critical'])
        
        insights.append(f"💎 **Platinum Elite**: {platinum} | 🏆 **Champions**: {champions} | 🚨 **High Risk Valuable**: {high_risk_valuable}")
        insights.append(f"⚠️ **At Risk**: {at_risk} | 💔 **Lost**: {lost} | 🔥 **Critical Priority**: {critical_priority} customers")
        
        # CLV insights
        if 'Estimated_CLV' in rfm_df.columns:
            avg_clv = rfm_df['Estimated_CLV'].mean()
            high_clv_customers = len(rfm_df[rfm_df['Estimated_CLV'] > avg_clv * 2])
            insights.append(f"💰 **High CLV Customers**: {high_clv_customers} customers (>{avg_clv*2:.0f} estimated value)")
        
        # Health insights
        if 'Customer_Health_Score' in rfm_df.columns:
            unhealthy = len(rfm_df[rfm_df['Customer_Health_Score'] < 40])
            if unhealthy > 0:
                insights.append(f"🏥 **Health Alert**: {unhealthy} customers have health scores below 40%")
    
    return insights

def prepare_rfm_export_data(rfm_df, behavioral_df):
    """
    Prepare comprehensive RFM data for CSV export with business-friendly formatting
    """
    if rfm_df.empty:
        return pd.DataFrame()
    
    # Create export-ready dataframe with clear column names
    export_df = rfm_df.copy()
    
    # Rename columns for business users
    column_mapping = {
        'Receiver Code': 'Customer_ID',
        'Customer Name': 'Customer_Name',
        'City': 'City',
        'Business Type': 'Business_Type',
        'Recency': 'Days_Since_Last_Order',
        'Frequency': 'Total_Orders',
        'Monetary': 'Total_Weight_KG',
        'Avg_Order_Value': 'Average_Order_Weight',
        'Total_Pieces': 'Total_Pieces_Delivered',
        'Return_Rate': 'Return_Rate_Percent',
        'Estimated_CLV': 'Estimated_Customer_Lifetime_Value',
        'Purchase_Velocity': 'Orders_Per_Month',
        'Customer_Health_Score': 'Health_Score_Percent',
        'Risk_Score': 'Risk_Score_0_100',
        'Risk_Level': 'Risk_Level',
        'Enhanced_Segment': 'Customer_Segment',
        'Segment_Confidence': 'Segment_Confidence_Percent',
        'Action_Recommendation': 'Recommended_Actions',
        'Priority_Level': 'Business_Priority'
    }
    
    # Apply column mapping
    export_df = export_df.rename(columns=column_mapping)
    
    # Format numeric columns for business readability
    if 'Health_Score_Percent' in export_df.columns:
        export_df['Health_Score_Percent'] = export_df['Health_Score_Percent'].round(1)
    if 'Return_Rate_Percent' in export_df.columns:
        export_df['Return_Rate_Percent'] = export_df['Return_Rate_Percent'].round(2)
    if 'Estimated_Customer_Lifetime_Value' in export_df.columns:
        export_df['Estimated_Customer_Lifetime_Value'] = export_df['Estimated_Customer_Lifetime_Value'].round(2)
    
    # Add timestamp
    export_df['Analysis_Date'] = datetime.now().strftime('%Y-%m-%d %H:%M')
    
    # Select key columns for export
    key_columns = [
        'Customer_ID', 'Customer_Name', 'City', 'Business_Type',
        'Customer_Segment', 'Business_Priority', 'Segment_Confidence_Percent',
        'Days_Since_Last_Order', 'Total_Orders', 'Total_Weight_KG',
        'Health_Score_Percent', 'Risk_Level', 'Estimated_Customer_Lifetime_Value',
        'Recommended_Actions', 'Analysis_Date'
    ]
    
    # Filter to available columns
    available_columns = [col for col in key_columns if col in export_df.columns]
    export_df = export_df[available_columns]
    
    return export_df