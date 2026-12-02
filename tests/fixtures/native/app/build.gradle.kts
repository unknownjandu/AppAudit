plugins { id("com.android.application") }

android {
    compileSdk = 36
    defaultConfig {
        applicationId = "org.example.trails"
        minSdk = 26
        targetSdk = 35
        versionCode = 42
        versionName = "2.4"
    }
    buildTypes {
        debug { isMinifyEnabled = false }
        release {
            isMinifyEnabled = true
            signingConfig = signingConfigs.getByName("release")
        }
    }
}

dependencies {
    implementation("com.google.firebase:firebase-crashlytics")
    implementation("com.android.billingclient:billing-ktx:8.0.0")
}
