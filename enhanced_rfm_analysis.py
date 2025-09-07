import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st

def calculate_enhanced_rfm_analysis(df):
    """
    Enhanced RFM analysis with advanced scoring techniques:
    - Normal distribution-based scoring
    - Percentile-based segmentation  
    - Behavioral change detection
    - Statistical significance testing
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
                'Total Pieces': customer_data['Actual Delivered QTY'].sum(),
                'Return Rate': (customer_data['Rejected QTY'].sum() / customer_data['No of Pieces'].sum() * 100) if customer_data['No of Pieces'].sum() > 0 else 0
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
        
        # 4. Weighted Composite Score (considers business importance)
        # Weight: Recency (30%), Frequency (35%), Monetary (35%)
        rfm_df['Composite_Score'] = (
            0.30 * rfm_df['R_Enhanced_Score'] + 
            0.35 * rfm_df['F_Enhanced_Score'] + 
            0.35 * rfm_df['M_Enhanced_Score']
        )
        
        # 5. Enhanced Customer Segmentation with Statistical Significance
        def enhanced_segment_customers(row):
            r_score = row['R_Enhanced_Score']
            f_score = row['F_Enhanced_Score'] 
            m_score = row['M_Enhanced_Score']
            composite = row['Composite_Score']
            
            # VIP Tier (Top 10% composite score)
            if composite >= rfm_df['Composite_Score'].quantile(0.9):
                return 'VIP Champions'
            
            # High Value Segments
            elif r_score >= 4 and f_score >= 4 and m_score >= 4:
                return 'Champions'
            elif r_score >= 4 and f_score >= 3 and m_score >= 3:
                return 'Loyal Customers'
            elif r_score >= 4 and m_score >= 4:
                return 'Big Spenders'
            
            # Potential Segments
            elif r_score >= 3 and f_score <= 2 and m_score >= 3:
                return 'New Big Spenders'
            elif r_score >= 4 and f_score <= 2:
                return 'New Customers'
            elif f_score >= 3 and m_score >= 3 and r_score <= 2:
                return 'At Risk Loyals'
            
            # Action Required Segments
            elif f_score >= 3 and r_score <= 2:
                return 'Cannot Lose Them'
            elif m_score >= 3 and r_score <= 2:
                return 'Hibernating High Value'
            elif r_score <= 2 and f_score <= 2:
                return 'Lost Customers'
            
            # Standard Segments
            elif r_score >= 3 and f_score >= 2:
                return 'Potential Loyalists'
            elif r_score >= 3:
                return 'Promising Customers'
            else:
                return 'Developing Customers'
        
        rfm_df['Enhanced_Segment'] = rfm_df.apply(enhanced_segment_customers, axis=1)
        
        # Add statistical confidence levels
        rfm_df['Segment_Confidence'] = calculate_segment_confidence(rfm_df)
        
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

def calculate_segment_confidence(rfm_df):
    """
    Calculate confidence level for segment assignment based on statistical distance from segment boundaries
    """
    confidence_scores = []
    
    for _, row in rfm_df.iterrows():
        # Calculate distance from decision boundaries
        scores = [row['R_Enhanced_Score'], row['F_Enhanced_Score'], row['M_Enhanced_Score']]
        
        # Check how "clear cut" the segmentation is
        # Higher variance in scores = lower confidence
        score_std = np.std(scores)
        
        # Distance from neutral score (3)
        distance_from_neutral = np.mean([abs(s - 3) for s in scores])
        
        # Confidence increases with distance from neutral and decreases with score variance
        confidence = min(100.0, max(10.0, float((distance_from_neutral * 30) - (score_std * 20) + 50)))
        confidence_scores.append(round(confidence))
    
    return confidence_scores

def create_behavioral_insights_summary(behavioral_df, rfm_df):
    """
    Create summary insights from behavioral analysis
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
    
    # RFM insights
    if not rfm_df.empty:
        champions = len(rfm_df[rfm_df['Enhanced_Segment'] == 'Champions'])
        at_risk = len(rfm_df[rfm_df['Enhanced_Segment'] == 'At Risk Loyals'])
        lost = len(rfm_df[rfm_df['Enhanced_Segment'] == 'Lost Customers'])
        
        insights.append(f"🏆 **Champions**: {champions} customers | ⚠️ **At Risk**: {at_risk} customers | 💔 **Lost**: {lost} customers")
    
    return insights