import streamlit as st
import pandas as pd

# Page Configuration
st.set_page_config(page_title="Baba's Tax Client Directory", layout="wide")

# Custom Styling & Header
st.markdown("<h1 style='text-align: center; color: #1E3A8A;'>💼 Baba's Tax Client Directory</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 18px;'>Client ka naam likhein aur unka mukammal data dekhein</p>", unsafe_allow_html=True)
st.write("---")

try:
    # Fresh data read karna bina kisi cache ke masle ke
    df = pd.read_csv("baba_clients_clean.csv")
    df = df.fillna("-")
    df = df.replace(['nan', 'NaN', 'NAN', ''], '-')
    
    # Search Input
    search_query = st.text_input("🔍 Search Client by Name (Naam likhein aur Enter dabayein):", "").strip().upper()

    if search_query:
        # Filter rows based on search
        filtered_df = df[df['NAME'].str.contains(search_query, na=False)]
        
        if not filtered_df.empty:
            st.success(f"🎉 Total {len(filtered_df)} clients mile!")
            
            for index, row in filtered_df.iterrows():
                with st.container():
                    st.markdown(f"### 👤 {row['NAME']} — ({row['TYPE']})")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.info("🔐 FBR Details")
                        st.write(f"**CNIC:** {row['CNIC']}")
                        st.write(f"**FBR Pass:** {row['FBR_PASS']}")
                        st.write(f"**FBR PIN:** {row['FBR_PIN']}")
                        
                    with col2:
                        st.info("🌐 SRB / Business Details")
                        st.write(f"**NTN:** {row['NTN']}")
                        st.write(f"**SRB Pass:** {row['SRB_PASS']}")
                        st.write(f"**SRB PIN:** {row['SRB_PIN']}")
                        
                    with col3:
                        st.info("📞 Contact Details")
                        st.write(f"**Email:** {row['EMAIL']}")
                        st.write(f"**Phone:** {row['PHONE']}")
                        
                st.markdown("---")
        else:
            st.error("❌ Is naam ka koi client nahi mila. Please spelling check karein.")
    else:
        st.info("💡 Data dekhne ke liye upar search bar mein naam likhna shuru karein.")
        st.markdown("### 📋 Recent Clients List (Top 5)")
        st.dataframe(df.head(5)[['NAME', 'TYPE', 'NTN', 'CNIC']])

except FileNotFoundError:
    st.error("❌ `baba_clients_clean.csv` file nahi mili. Pehle data_clean.py run karke file banayein.")