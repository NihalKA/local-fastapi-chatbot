import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import ollama
import json

# Configuration
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Product Component Dashboard",
    page_icon="📦",
    layout="wide"
)

# Title
st.title("📦 Product Component Dashboard")
st.markdown("---")

# Sidebar
st.sidebar.header("Navigation")
page = st.sidebar.radio("Go to", ["Products Overview", "Product Details", "AI Chatbot", "API Health"])

# Helper function to make API calls
def call_api(endpoint):
    try:
        response = requests.get(f"{API_URL}{endpoint}")
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.ConnectionError:
        return None, "❌ Cannot connect to API. Make sure FastAPI is running on http://localhost:8000"
    except requests.exceptions.HTTPError as e:
        return None, f"❌ API Error: {e}"
    except Exception as e:
        return None, f"❌ Error: {str(e)}"

# Page: Products Overview
if page == "Products Overview":
    st.header("All Products")

    data, error = call_api("/products")

    if error:
        st.error(error)
    else:
        # Display as table
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)

        # Display as metrics
        st.markdown("### Quick Stats")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Products", len(data))
        with col2:
            total_components = sum(p['component_count'] for p in data)
            st.metric("Total Components", total_components)
        with col3:
            avg_components = total_components / len(data) if data else 0
            st.metric("Avg Components/Product", f"{avg_components:.1f}")

# Page: Product Details
elif page == "Product Details":
    st.header("Product Details")

    # Get list of products for dropdown
    products_data, error = call_api("/products")

    if error:
        st.error(error)
    else:
        product_names = [p['product_name'] for p in products_data]
        selected_product = st.selectbox("Select a product", product_names)

        if selected_product:
            # Get product details
            details, error = call_api(f"/products/{selected_product}")

            if error:
                st.error(error)
            else:
                # Display product info
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Product Name", details['product_name'])
                with col2:
                    st.metric("Version", details['version'])

                # Display components
                st.markdown("### Components")
                components_df = pd.DataFrame(details['components'])
                st.dataframe(components_df, use_container_width=True)

                # Export button
                if st.button("Export to CSV"):
                    csv = components_df.to_csv(index=False)
                    st.download_button(
                        label="Download CSV",
                        data=csv,
                        file_name=f"{selected_product}_components.csv",
                        mime="text/csv"
                    )

# Page: AI Chatbot
elif page == "AI Chatbot":
    st.header("🤖 AI Product Assistant")
    st.markdown("Ask questions about products in natural language!")

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask me anything about products..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get product data from API
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                # Fetch all product data
                products_data, error = call_api("/products/full/all")

                if error:
                    response = f"Sorry, I couldn't fetch the product data. Error: {error}"
                    st.error(response)
                else:
                    # Create context for Ollama
                    context = f"""You are a helpful assistant for a product management system.
Here is the current product data:

{json.dumps(products_data, indent=2)}

User question: {prompt}

Please provide a helpful, concise answer based on the data above. If the question asks for specific products, components, or versions, extract that information from the data. Format your response in a clear, easy-to-read way."""

                    try:
                        # Call Ollama
                        response_stream = ollama.chat(
                            model='llama3.2',
                            messages=[{
                                'role': 'user',
                                'content': context
                            }],
                            stream=True
                        )

                        # Stream the response
                        response = ""
                        response_placeholder = st.empty()
                        for chunk in response_stream:
                            if 'message' in chunk and 'content' in chunk['message']:
                                response += chunk['message']['content']
                                response_placeholder.markdown(response + "▌")

                        response_placeholder.markdown(response)

                    except Exception as e:
                        response = f"Sorry, I encountered an error with Ollama: {str(e)}\n\nMake sure Ollama is running with: `ollama serve`"
                        st.error(response)

                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})

    # Clear chat button
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

    # Example queries
    with st.expander("💡 Example Questions"):
        st.markdown("""
        - What products do we have?
        - Show me all components in ProductA
        - Which products have version greater than 2.0?
        - List all components that were updated in November 2024
        - What is the latest version of ProductB?
        - How many components does each product have?
        """)

# Page: API Health
elif page == "API Health":
    st.header("API Health Check")

    data, error = call_api("/health")

    if error:
        st.error(error)
    else:
        st.success("✅ API is healthy!")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Status", data['status'])
        with col2:
            st.metric("Service", data['service'])

        st.info(f"Last checked: {data['timestamp']}")

        # Show all endpoints
        st.markdown("### Available Endpoints")
        endpoints_data, _ = call_api("/")
        if endpoints_data:
            for endpoint, path in endpoints_data['endpoints'].items():
                st.code(f"{path}", language="text")

# Footer
st.markdown("---")
st.markdown("*POC Dashboard - FastAPI + Streamlit*")
