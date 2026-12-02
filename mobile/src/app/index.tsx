import { useNavigation } from "expo-router";
import { Image, StyleSheet, Text, useWindowDimensions } from "react-native";
import { Button, Surface } from "react-native-paper";
import './index.css';

export default function Index() {
  const { width, height } = useWindowDimensions();
  // The logo gets at most 35% of the screen height, so the buttons always fit
  const logoSize = Math.min(width * 0.7, height * 0.35, 320);
  const nav = useNavigation();
  return (
    <Surface style={styles.container}>
      <Image
        style={[styles.logo, { width: logoSize, height: logoSize }]}
        source={require("../images/logo.png")}
      />
      <Text style={styles.welcomeText}>Welcome to MicroStore</Text>
      <Button mode="contained-tonal" style={styles.button} onPress={() => nav.navigate("Login")}>Login</Button>
      <Button mode="contained-tonal" style={styles.button}>Register</Button>
    </Surface>
  )
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    width: "100%",
    padding: 10,
    alignItems: "center",
    justifyContent: "center",
  },
  button: {
    marginTop: 5,
    marginBottom: 5,
    alignItems: "center",
  },
  welcomeText: {
    fontSize: 20,
    marginBottom: 20
  },
  logo: {
    resizeMode: "contain",
    marginBottom: 10,
    borderRadius: 20
  }
});
