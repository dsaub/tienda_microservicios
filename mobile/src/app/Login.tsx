import { useNavigation } from "expo-router";
import { useState } from "react";
import { StyleSheet } from 'react-native';
import { Button, Portal, Snackbar, Surface, Text, TextInput } from "react-native-paper";
const Login = () => {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [alertVisible, setAlertVisible] = useState(false);
    const [alertMessage, setAlertMessage] = useState("");
    const loginAction = async () => {
        try {
            const response = await fetch("https://tienda.app.elordenador.org/api/auth/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({email,password})
            });
            if (!response.ok) {
                if (response.status === 401) {
                    setAlertMessage("El usuario y/o la contraseña son incorrectos");
                    setAlertVisible(true);
                } else if (response.status === 403) {
                    setAlertMessage("Debe de verificar primero la cuenta para poder usarla");
                    setAlertVisible(true);
                } else {
                    throw new Error(`Error HTTP: ${response.status}`);
                }
            }
            const data = await response.json();
            console.log(data);

        } catch (error) {
            console.error("Error al iniciar sesión:", error);
        }
    };
    const nav = useNavigation();
    return (
        <Surface style={styles.container}>  
            <Text style={styles.title} variant="displayMedium">Iniciar sesión</Text>
            <Surface elevation={3} style={styles.loginSurface}>
                <TextInput style={styles.inputs} label="Correo Electrónico" value={email} onChangeText={setEmail} />
                <TextInput style={styles.inputs} label="Contraseña" value={password} onChangeText={setPassword} secureTextEntry />
                
            </Surface>
            <Button mode="contained-tonal" style={styles.loginBtn} onPress={loginAction}>Login</Button>
            <Portal>
                <Snackbar
                    visible={alertVisible}
                    onDismiss={() => setAlertVisible(false)}
                    duration={3000}
                    action={{ label: "Cerrar", onPress: () => setAlertVisible(false) }}>
                    {alertMessage}
                </Snackbar>
            </Portal>
        </Surface>
    )
}
const styles = StyleSheet.create({
    loginSurface: {
        padding: 10,
        borderRadius: 10,
        marginLeft: 10,
        marginRight: 10,
        marginBottom: 20
    },
    inputs: {
        marginBottom: 5,
        marginTop: 5
    }, 
    container: {
        flex: 1,
        width: "100%",
        padding: 10,
    },
    title: {
        textAlign: "center",
        marginLeft: "auto",
        marginRight: "auto",
        marginBottom: 20,
        marginTop: 40
    },
    loginBtn: {
        margin: 20
    }
})
export default Login;