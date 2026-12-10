
# Literature Review – KrishiSathi AI

## 1. Introduction

Agriculture plays an important role in the economy and livelihood of a large population. However, farmers face several challenges, including crop diseases, unpredictable weather, soil-related problems, improper fertilizer usage, water scarcity, changing market prices, and difficulty finding suitable buyers. Traditional farming practices often depend on experience and manual observation, which may not always provide accurate or timely information.

Recent developments in Artificial Intelligence (AI), Machine Learning (ML), Deep Learning, and the Internet of Things (IoT) have created new opportunities for improving agricultural practices. These technologies help collect agricultural data, identify crop diseases, predict crop yield, recommend suitable fertilizers, monitor soil conditions, and support better farming decisions.

Several researchers have explored the use of these technologies in individual agricultural applications. Studies have investigated image-based crop disease detection, machine-learning-based yield prediction, soil-based crop recommendations, IoT-enabled irrigation, weather forecasting, and agricultural market-price prediction [1–30].

This literature review examines existing research and technologies related to smart agriculture. It identifies the methods used, their benefits, limitations, and research gaps. The findings are used to understand how KrishiSathi AI can combine different agricultural services into a single intelligent advisory platform.

## 2. Major Research Areas in Smart Agriculture

### 2.1 Crop Disease Detection Using Artificial Intelligence

Crop diseases can significantly affect agricultural productivity and the quality of harvested crops. Traditionally, farmers identify diseases by observing visible symptoms on leaves, stems, and fruits. However, manual identification may be difficult, particularly when symptoms of different diseases appear similar.

Researchers have explored image processing and deep learning techniques to automate crop disease identification. Mohanty et al. [1] demonstrated the use of deep convolutional neural networks for identifying plant diseases from leaf images. Ferentinos [2] also investigated deep learning models for plant disease detection and diagnosis. These studies show the potential of image-based systems to support faster and more consistent disease identification.

Kamilaris and Prenafeta-Boldú [3] reviewed deep learning applications in agriculture and highlighted their use in image classification, crop monitoring, and agricultural decision-making. More recent research has continued to explore improved deep learning architectures and computer vision techniques for identifying plant diseases [4–7].

**Common techniques used:**
- Convolutional Neural Networks (CNN).
- Image processing and image augmentation.
- Transfer learning.
- Deep learning-based image classification.
- Computer vision techniques.

**Limitations identified:**
- Model performance depends on the quality and diversity of training images.
- Images captured under real field conditions may differ from controlled datasets.
- Some models may not perform equally well across different crops and regions.
- Image-based predictions may not explain the reason behind a particular diagnosis.

These findings support the inclusion of an AI-based crop disease detection module in KrishiSathi AI.

### 2.2 Crop Yield Prediction

Crop yield prediction helps farmers estimate the expected agricultural production before harvesting. It can support decisions related to crop planning, resource management, storage, and marketing.

Van Klompenburg et al. [8] reviewed machine learning methods used for crop yield prediction and discussed the importance of agricultural and environmental data. Other studies have investigated the use of machine learning models with historical crop production, rainfall, soil, and weather information [9–12].

Machine learning models can identify patterns in historical agricultural data and use them to estimate future crop production. The accuracy of these predictions depends on the availability of reliable datasets and the selection of suitable input features.

**Common techniques used:**
- Linear Regression.
- Decision Trees.
- Random Forest.
- Support Vector Regression.
- Artificial Neural Networks.
- Time-series forecasting methods.

**Limitations identified:**
- Agricultural data may be incomplete or inconsistent.
- Yield depends on several changing factors, including rainfall, temperature, soil quality, and farming practices.
- Models trained on one geographical region may not generalize well to another.
- Unexpected weather events can affect prediction accuracy.

KrishiSathi AI can use historical crop production and relevant environmental information to provide estimated yield predictions.

### 2.3 Crop and Fertilizer Recommendation

Selecting a suitable crop and applying the correct amount of fertilizer are important for improving agricultural productivity. Crop selection depends on factors such as soil nutrients, soil pH, temperature, humidity, rainfall, and geographical conditions.

Research has explored machine learning techniques to recommend suitable crops using soil and environmental parameters. Studies on crop and fertilizer recommendation systems have investigated the use of classification models and agricultural datasets to generate recommendations [13–17].

These systems can help farmers make informed decisions by analysing available soil and environmental information instead of relying only on general recommendations.

**Common input parameters:**
- Nitrogen (N), Phosphorus (P), and Potassium (K).
- Soil pH.
- Temperature.
- Humidity.
- Rainfall.
- Soil moisture.

**Common techniques used:**
- Decision Tree.
- Random Forest.
- Support Vector Machine.
- K-Nearest Neighbours.
- Ensemble learning.
- Classification-based recommendation models.

**Limitations identified:**
- Recommendations depend on accurate soil information.
- Soil conditions can vary within the same agricultural field.
- Some systems use limited crop categories or datasets.
- Fertilizer recommendations should consider local soil conditions and crop requirements.

The findings indicate that KrishiSathi AI can provide crop and fertilizer recommendations based on soil properties and environmental conditions.

### 2.4 IoT-Based Smart Agriculture and Irrigation

The Internet of Things has made it possible to collect agricultural information through connected sensors and devices. IoT-based agricultural systems can monitor soil moisture, temperature, humidity, and other environmental parameters.

Liakos et al. [18] reviewed machine learning applications in agriculture, including the use of data collected from agricultural environments. Other research has investigated IoT-based monitoring and automated irrigation systems to improve water management [19–23].

Smart irrigation systems can use soil moisture readings to determine when crops require water. Sensor data can be transmitted to a central platform where it can be analysed to support irrigation decisions.

**Common technologies used:**
- Soil moisture sensors.
- Temperature and humidity sensors.
- ESP32 and Arduino-based controllers.
- Wireless Sensor Networks.
- Wi-Fi, GSM, and other communication technologies.
- Cloud-based monitoring systems.

**Benefits:**
- Real-time monitoring of agricultural conditions.
- Better water management.
- Reduced need for continuous manual observation.
- Improved availability of field information.
- Possibility of automated irrigation.

**Limitations identified:**
- Sensors and communication devices increase implementation costs.
- Sensor readings may require calibration.
- Network connectivity may be unreliable in rural areas.
- Large-scale sensor deployment can be difficult to maintain.
- IoT devices may introduce security and data privacy concerns.

These studies provide a foundation for exploring IoT integration in KrishiSathi AI, particularly for monitoring field conditions and supporting future smart irrigation features.

### 2.5 Weather Advisory and Agricultural Decision Support

Weather conditions directly influence crop growth, irrigation requirements, disease development, and agricultural production. Changes in rainfall, temperature, humidity, and other environmental conditions can create difficulties for farmers.

Research on smart agriculture has explored the integration of weather information, sensor readings, and machine learning models to support agricultural decision-making [18–23, 27–30].

Weather-related information can help farmers plan irrigation, understand changing environmental conditions, and prepare for possible agricultural risks. Combining weather information with crop and soil data can make agricultural recommendations more relevant.

**Important weather parameters include:**
- Temperature.
- Rainfall.
- Humidity.
- Wind conditions.
- Seasonal weather patterns.

**Limitations identified:**
- Weather conditions can change unexpectedly.
- Forecast accuracy depends on the quality and location of the data.
- General weather information may not reflect the exact conditions of an individual farm.
- Farmers may find it difficult to interpret raw weather information without practical guidance.

KrishiSathi AI can use weather information to provide understandable agricultural advisories and support better farming decisions.

### 2.6 Agricultural Market Price Prediction and Market Intelligence

Farmers often face uncertainty when deciding when and where to sell their crops. Agricultural market prices can change due to demand, supply, seasonal patterns, transportation costs, weather conditions, and government policies.

Recent studies have explored machine learning and forecasting techniques for predicting agricultural commodity prices [24–26]. These approaches analyse historical market information to identify price patterns and estimate possible future trends.

Market intelligence systems can help farmers understand market conditions and compare available selling opportunities. In addition to price prediction, information about buyers, market locations, and group selling can support better marketing decisions.

**Common techniques used:**
- Linear Regression.
- Random Forest.
- Decision Tree.
- Time-series analysis.
- Gradient Boosting.
- Machine learning-based forecasting.

**Limitations identified:**
- Market prices may fluctuate rapidly.
- Historical data alone may not explain sudden price changes.
- Market information may be incomplete or delayed.
- Price prediction does not guarantee the actual selling price.
- Small farmers may have limited access to market information and suitable buyers.

KrishiSathi AI aims to address these challenges by combining market-price information with profit estimation, buyer recommendations, and group-selling support.

### 2.7 Integrated Smart Agriculture Platforms

Many existing studies focus on a particular agricultural problem, such as disease detection, irrigation, crop recommendation, or yield prediction. However, farmers generally need information about several aspects of farming at the same time.

Research on integrated smart agriculture explores the combination of AI, ML, IoT, and data-driven decision-support systems [27–30]. Such systems aim to connect agricultural information from multiple sources and provide more useful recommendations.

An integrated platform can combine crop health information, soil conditions, weather data, yield estimates, and market information. This approach can reduce the need for farmers to use multiple separate applications.

KrishiSathi AI follows this integrated approach by bringing several agricultural services together in one platform.

## 3. Review of Selected Research Studies

The following table provides an overview of the research areas covered by the selected literature.

| No. | Research area | Study / Authors | Main focus |
|---|---|---|---|
| 1 | Disease detection | Mohanty et al. (2016) [1] | Deep learning for plant disease identification using leaf images. |
| 2 | Disease detection | Ferentinos (2018) [2] | Deep learning models for plant disease detection and diagnosis. |
| 3 | Smart agriculture | Kamilaris and Prenafeta-Boldú (2018) [3] | Review of deep learning applications in agriculture. |
| 4 | Disease detection | Shoaib et al. (2023) [4] | Research related to AI-based plant disease detection. |
| 5 | Disease detection | Pacal et al. (2024) [5] | Recent deep learning approaches for plant disease identification. |
| 6 | Disease detection | Upadhyay et al. (2025) [6] | Recent developments in deep learning-based disease detection. |
| 7 | Disease detection | Nyawose et al. (2025) [7] | Image-based approaches for agricultural disease identification. |
| 8 | Yield prediction | van Klompenburg et al. (2020) [8] | Review of machine learning methods for crop yield prediction. |
| 9 | Yield prediction | Bondre and Mahagaonkar (2019) [9] | Machine learning applications in crop yield prediction. |
| 10 | Yield prediction | Agarwal and Tarar (2021) [10] | Prediction of agricultural production using machine learning. |
| 11 | Yield prediction | Shawon et al. (2025) [11] | Recent machine learning approaches for crop yield prediction. |
| 12 | Yield prediction | Liu et al. (2026) [12] | Recent research related to agricultural prediction and remote sensing. |
| 13 | Crop recommendation | Patel and Patel (2023) [13] | Machine learning-based crop recommendation. |
| 14 | Crop recommendation | Musanase et al. (2023) [14] | AI and data-driven approaches for agricultural recommendations. |
| 15 | Fertilizer recommendation | Dey et al. (2024) [15] | Intelligent agricultural recommendation methods. |
| 16 | Crop recommendation | Venkateswara and Padmanaban (2025) [16] | Machine learning applications in crop recommendation. |
| 17 | Crop recommendation | Goud and Rathikarani (2025) [17] | Agricultural recommendation and intelligent farming methods. |
| 18 | Smart agriculture | Liakos et al. (2018) [18] | Machine learning applications in agriculture. |
| 19 | Irrigation | E.G. and Bala (2024) [19] | Research related to smart irrigation and agricultural water management. |
| 20 | Irrigation | Systematic Review and Meta-Analysis of Intelligent Irrigation Systems (2024) [20] | Review of IoT, remote sensing, and AI-based irrigation systems. |
| 21 | Irrigation | IoT-Based Automated Solutions for Irrigation Management (2024) [21] | IoT technologies for automated irrigation management. |
| 22 | Precision agriculture | AIoT for Precision Agriculture (2025) [22] | Integration of AI and IoT in precision agriculture. |
| 23 | Irrigation | Sharma et al. (2025) [23] | Recent research related to smart agricultural monitoring and irrigation. |
| 24 | Market prediction | Short-Term Forecasting of Agriculture Commodities in Context of Indian Market (2021) [24] | Agricultural commodity price forecasting in the Indian market. |
| 25 | Market prediction | Mahajan et al. (2026) [25] | Machine learning models for agricultural commodity price forecasting. |
| 26 | Market prediction | Manogna et al. (2025) [26] | Agricultural market and commodity price prediction. |
| 27 | Smart agriculture | Ajith et al. (2025) [27] | Integrated intelligent agricultural technologies. |
| 28 | Smart agriculture | Sharafat et al. (2025) [28] | AI-based agricultural systems and applications. |
| 29 | Smart agriculture | Sudha and Loret (2026) [29] | Recent developments in intelligent agricultural systems. |
| 30 | Smart agriculture | Umamaheswari and D. K. (2026) [30] | Machine learning classification techniques for smart agriculture. |

*Note: This is a topic-level overview of the selected references, not a claim that every paper uses the exact methods or features listed in the table. Verify the complete bibliographic metadata and individual study findings before final submission.*

## 4. Comparative Analysis of Existing Research

The reviewed studies show that AI, ML, and IoT technologies can support different agricultural activities. However, each research area has its own requirements and limitations.

| Research area | Common approaches | Main advantage | Common limitation |
|---|---|---|---|
| Crop disease detection | CNN, image processing, deep learning | Faster identification of crop diseases | Requires diverse and good-quality images |
| Yield prediction | Regression, Random Forest, time-series models | Helps estimate expected production | Depends on reliable historical and environmental data |
| Crop recommendation | Decision Tree, Random Forest, classification | Helps select suitable crops | Requires accurate soil and weather information |
| Fertilizer recommendation | ML classification and recommendation models | Supports better fertilizer selection | Recommendations depend on soil nutrient data |
| Smart irrigation | IoT sensors and automated systems | Helps monitor soil moisture and water requirements | Hardware cost and connectivity issues |
| Weather advisory | Weather data and predictive models | Helps farmers plan agricultural activities | Weather uncertainty and regional variation |
| Market prediction | Regression and time-series forecasting | Helps understand possible market trends | Prices can change due to unexpected factors |
| Integrated agriculture | AI, ML, IoT, and decision-support systems | Combines multiple agricultural services | Data integration and system complexity |

### 4.1 Key Observations

1. Deep learning and image processing are widely explored for identifying crop diseases.
2. Machine learning models can analyse historical agricultural data for yield prediction.
3. Soil nutrients and environmental parameters are important inputs for crop and fertilizer recommendation.
4. IoT sensors can provide real-time information about agricultural conditions.
5. Weather information can improve the relevance of agricultural recommendations.
6. Machine learning can be used to analyse historical agricultural market prices.
7. Combining different agricultural services can provide more complete support to farmers.

## 5. Existing Platforms and Their Limitations

Several agricultural platforms and digital services provide farmers with information about crop management, weather, markets, and agricultural practices.

Some platforms focus on government agricultural services and information, while others provide crop advisory, market information, or digital farming solutions.

Existing agricultural platforms demonstrate the importance of providing accessible digital services to farmers. However, services may be distributed across different applications and websites. Farmers may need to switch between platforms to access disease information, weather updates, crop recommendations, and market details.

The following table presents a general comparison of agricultural service categories.

| Platform / service category | Main purpose | Possible limitation |
|---|---|---|
| Government agricultural portals | Agricultural schemes and official information | Information may be distributed across different services |
| Weather applications | Weather forecasts and alerts | May not provide crop-specific recommendations |
| Crop disease applications | Identification of crop diseases | May focus mainly on image-based diagnosis |
| Digital agricultural marketplaces | Connecting farmers with buyers | May not provide complete crop-management support |
| Smart farming systems | Sensor-based monitoring and automation | Hardware and installation costs may be high |

KrishiSathi AI aims to provide a unified platform where farmers can access multiple agricultural services through a single system.

## 6. Research Gaps Identified

Based on the reviewed research areas, the following gaps have been identified:

### 6.1 Lack of Integration

Many research studies focus on a single agricultural problem. There is a need for platforms that combine disease detection, yield prediction, crop recommendation, weather advisory, and market intelligence.

### 6.2 Limited Availability of Reliable Data

AI models require good-quality datasets. Incomplete, outdated, or region-specific datasets may reduce the reliability of predictions.

### 6.3 Regional Differences in Agriculture

Soil conditions, climate, crop varieties, and farming practices differ between geographical regions. A model trained using data from one region may not provide equally accurate results in another.

### 6.4 Limited Real-Time Monitoring

Some agricultural recommendation systems depend mainly on static datasets. Integrating IoT sensors can help collect updated information about field conditions.

### 6.5 Market Information Challenges

Farmers may not have easy access to updated market prices, suitable buyers, and information about selling opportunities. Market-price forecasting also remains difficult because agricultural prices are affected by several changing factors.

### 6.6 Accessibility and Usability

Agricultural systems should provide information in a simple and understandable manner. Complex technical outputs may be difficult for farmers who are not familiar with digital technologies.

### 6.7 Cost and Connectivity

IoT hardware, internet connectivity, and system maintenance can increase implementation costs. Solutions should consider the practical limitations of rural agricultural environments.

## 7. Relevance of the Literature Review to KrishiSathi AI

The reviewed research provides a foundation for the development of KrishiSathi AI. The project aims to combine different intelligent agricultural services into a single platform.

The following table connects the reviewed research areas with the proposed project modules.

| KrishiSathi AI module | Research area used | Proposed functionality |
|---|---|---|
| Crop Disease Detection | Deep learning and computer vision | Analyse crop images to identify possible diseases |
| Crop Yield Prediction | Machine learning and historical agricultural data | Estimate expected crop production |
| Fertilizer Recommendation | Soil analysis and classification models | Suggest suitable fertilizers based on available soil information |
| Weather Advisory | Weather information and predictive analysis | Provide weather-related agricultural guidance |
| Market Price Intelligence | Time-series analysis and machine learning | Display market information and possible price trends |
| Profit Estimation | Yield, cost, and market-price information | Estimate possible agricultural profit |
| Buyer Recommendations | Market intelligence | Help farmers identify potential buyers |
| Group Selling | Digital agricultural platforms | Support farmers in coordinating collective selling |

By combining these modules, KrishiSathi AI aims to make agricultural information more accessible and useful for farmers.

The project also considers the possibility of IoT integration using sensors and microcontrollers such as ESP32. This can support the collection of field information, including soil moisture, temperature, and humidity, for future agricultural monitoring and advisory features.

## 8. Future Scope

The literature review identifies several opportunities for further development of smart agriculture systems.

1. **Improved AI models:** More diverse agricultural datasets can be used to improve model performance.
2. **IoT integration:** Sensors can provide real-time soil and environmental information.
3. **Regional language support:** Agricultural recommendations can be made easier to understand through local language support.
4. **Explainable AI:** Showing the reasons behind AI-generated recommendations can improve user understanding and trust.
5. **Better market intelligence:** Additional market information can improve price analysis and buyer recommendations.
6. **Mobile accessibility:** A mobile-friendly platform can make agricultural services easier to access.
7. **Data security:** Farmer information and agricultural records should be handled securely.
8. **Scalability:** The system can be extended to support more crops, geographical regions, and agricultural services.

## 9. Conclusion

The literature review of 30 selected research references highlights the growing role of Artificial Intelligence, Machine Learning, Deep Learning, and the Internet of Things in modern agriculture.

Research in crop disease detection demonstrates the potential of computer vision and deep learning for identifying plant diseases. Studies on crop yield prediction and crop recommendation show how machine learning can analyse historical agricultural, soil, and environmental data. IoT-based research highlights the importance of real-time monitoring and smart irrigation, while market forecasting studies demonstrate the potential of data-driven techniques for analysing agricultural commodity prices.

Although these technologies provide useful solutions, several challenges remain, including limited datasets, regional differences, hardware costs, connectivity issues, and the lack of integration between separate agricultural services.

KrishiSathi AI aims to address these challenges by bringing crop disease detection, yield prediction, fertilizer recommendation, weather advisory, market-price intelligence, profit estimation, buyer recommendations, and group selling together in one platform.

The overall objective is to develop an accessible and intelligent agricultural support system that can help farmers make more informed decisions and improve the management of agricultural activities.

## 10. References

### A. Crop Disease Detection and Deep Learning

[1] S. P. Mohanty, D. P. Hughes, and M. Salathé, “Using Deep Learning for Image-Based Plant Disease Detection,” *Frontiers in Plant Science*, vol. 7, 2016.  
https://doi.org/10.3389/fpls.2016.01419

[2] K. P. Ferentinos, “Deep learning models for plant disease detection and diagnosis,” *Computers and Electronics in Agriculture*, vol. 145, pp. 311–318, 2018.  
https://doi.org/10.1016/j.compag.2018.01.009

[3] A. Kamilaris and F. X. Prenafeta-Boldú, “Deep learning in agriculture: A survey,” *Computers and Electronics in Agriculture*, vol. 147, pp. 70–90, 2018.  
https://doi.org/10.1016/j.compag.2018.02.016

[4] Shoaib et al. (2023), research reference on AI and plant disease detection.  
https://doi.org/10.3389/fpls.2023.1158933

[5] Pacal et al. (2024), research on deep learning approaches for plant disease detection.  
https://doi.org/10.1007/s10462-024-10944-7

[6] Upadhyay et al. (2025), research on recent deep learning methods for plant disease detection.  
https://doi.org/10.1007/s10462-024-11100-x

[7] Nyawose et al. (2025), research related to image-based agricultural disease detection.  
https://doi.org/10.3390/jimaging11100326

### B. Crop Yield Prediction

[8] T. van Klompenburg, A. Kassahun, and C. Catal, “Crop yield prediction using machine learning: A systematic literature review,” *Computers and Electronics in Agriculture*, vol. 177, 2020.  
https://doi.org/10.1016/j.compag.2020.105709

[9] P. Bondre and R. Mahagaonkar (2019), research on crop yield prediction using machine learning.  
https://doi.org/10.33564/IJEAST.2019.v04i05.055

[10] A. Agarwal and S. Tarar (2021), research on agricultural prediction using machine learning.  
https://doi.org/10.1088/1742-6596/1714/1/012012

[11] Shawon et al. (2025), research related to machine learning-based crop yield prediction.  
https://doi.org/10.1016/j.atech.2024.100718

[12] Liu et al. (2026), research related to agricultural prediction and remote sensing.  
https://doi.org/10.1016/j.jag.2026.105129

### C. Crop and Fertilizer Recommendation

[13] Patel and Patel (2023), research on machine learning-based crop recommendation.  
https://doi.org/10.12944/CARJ.11.1.12

[14] Musanase et al. (2023), research on intelligent and data-driven agricultural systems.  
https://doi.org/10.3390/agriculture13112141

[15] Dey et al. (2024), research related to agricultural recommendation systems.  
https://doi.org/10.1016/j.heliyon.2024.e25112

[16] Venkateswara and Padmanaban (2025), research related to crop recommendation and agricultural prediction.  
https://doi.org/10.1038/s41598-025-26910-4

[17] Goud and Rathikarani (2025), research related to intelligent agricultural recommendation systems.  
https://doi.org/10.12944/CARJ.13.3.4

### D. IoT and Smart Irrigation

[18] A. Liakos et al. (2018), “Machine Learning in Agriculture: A Review,” *Sensors*, vol. 18, no. 8, 2018.  
https://doi.org/10.3390/s18082674

[19] E. G. and Bala (2024), research related to smart irrigation and agricultural water management.  
https://doi.org/10.1002/agj2.21344

[20] “A Systematic Review and Meta-Analysis of Intelligent Irrigation Systems,” *IEEE Access*, 2024.  
https://doi.org/10.1109/ACCESS.2024.3421322

[21] “IoT-Based Automated Solutions for Irrigation Management,” *Sensors*, 2024.  
https://doi.org/10.3390/s24237480

[22] “AIoT for Precision Agriculture,” *Agricultural Technology*, 2025.  
https://doi.org/10.1016/j.atech.2025.101629

[23] Sharma et al. (2025), research related to smart agriculture and irrigation.  
https://doi.org/10.1016/j.compag.2025.111008

### E. Agricultural Market Intelligence and Price Forecasting

[24] “Short-Term Forecasting of Agriculture Commodities in Context of Indian Market,” 2021.  
https://doi.org/10.1155/2021/9939906

[25] Mahajan et al. (2026), “Forecasting Agricultural Commodity Prices Using Machine Learning Models.”  
https://doi.org/10.1007/s44564-026-00015-0

[26] Manogna et al. (2025), research related to agricultural market and commodity price prediction.  
https://doi.org/10.1038/s41598-025-05103-z

### F. Integrated Smart Agriculture

[27] Ajith et al. (2025), research related to intelligent agricultural technologies.  
https://doi.org/10.1007/s44187-025-00338-1

[28] Sharafat et al. (2025), research related to AI-based smart agriculture.  
https://doi.org/10.1016/j.atech.2025.101263

[29] Sudha and Loret (2026), research related to intelligent agricultural systems.  
https://doi.org/10.1007/s44274-025-00305-8

[30] M. Umamaheswari and D. K. (2026), “Machine Learning Classification Techniques for Smart Agriculture: A Review of Disease Detection and Crop Recommendation,” *Frontiers in Artificial Intelligence*, 2026.  
https://doi.org/10.3389/frai.2026.1878006
