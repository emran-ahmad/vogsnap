import { Platform, StyleSheet } from "react-native";

export const local = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: "#000",
    },
    background: {
        ...StyleSheet.absoluteFillObject,
        opacity: 0.2,
    },
    form: {
        padding: 24,
        paddingTop: Platform.OS === "ios" ? 80 : 60,
        paddingBottom: 40,
    },
    logoContainer: {
        alignSelf: "center",
        marginBottom: 24,
        width: 100,
        height: 100,
        borderRadius: 50,
        overflow: "hidden",
        borderWidth: 2,
        borderColor: "#fff",
        justifyContent: "center",
        alignItems: "center",
        backgroundColor: "rgba(255,255,255,0.1)",
    },
    logoPlaceholder: {
        justifyContent: "center",
        alignItems: "center",
    },
    logoText: {
        color: "#ccc",
        marginTop: 6,
        fontSize: 12,
    },
    logoImage: {
        width: "100%",
        height: "100%",
        resizeMode: "cover",
    },
});
