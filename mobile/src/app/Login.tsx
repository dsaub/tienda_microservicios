import { useNavigation } from "expo-router";
import { StyleSheet } from 'react-native';
import { Button, Surface, Text, TextInput } from "react-native-paper";
const Login = () => {
    const nav = useNavigation();
    return (
        <Surface style={styles.container}>  
            <Text style={styles.title} variant="displayMedium">Iniciar sesión</Text>
            <Surface elevation={3} style={styles.loginSurface}>
                <TextInput style={styles.inputs} label="Correo Electrónico" />
                <TextInput style={styles.inputs} label="Contraseña" />
                
            </Surface>
            <Button mode="contained-tonal" style={styles.loginBtn}>Login</Button>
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