package me.elordenador.tienda.auth.model;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.GetMapping;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;

@Entity
@Table(name = "users")
public class User implements UserDetails {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Getter
    @Setter
    private Long id;

    @Column(nullable = false, unique = true)
    @Getter
    @Setter
    private String email;

    private static final PasswordEncoder PASSWORD_ENCODER = new BCryptPasswordEncoder();

    @Column(nullable = false)
    @Getter
    private String password;

    @Column(name = "password_version", nullable = false)
    @Getter @Setter
    private int passwordVersion = 1;

    @Column(nullable = false, length = 150)
    @Getter @Setter
    private String fullname;

    @Column(nullable = false, length = 150, unique = true)
    @Getter @Setter
    private String username;

    @Column(name = "is_admin", nullable = false)
    @Getter @Setter
    private boolean admin = false;

    @Column(name = "is_seller", nullable = false)
    @Getter @Setter
    private boolean seller = false;

    @Column(nullable = false)
    @Getter @Setter
    private boolean enabled = true;

    @Column(name = "created_at", nullable = false, updatable = false)
    @Getter
    private LocalDateTime createdAt;

    @Column(name = "updated_at", nullable = false)
    @Getter
    private LocalDateTime updatedAt;

    @Column(nullable = false)
    @Getter @Setter
    private String locale = "en_GB";

    @Column(nullable = false)
    @Getter @Setter
    private boolean confirmed = false;

    @PrePersist
    protected void onCreate() {
        this.createdAt = LocalDateTime.now();
        this.updatedAt = LocalDateTime.now();
    }

    @PreUpdate
    protected void onUpdate() {
        this.updatedAt = LocalDateTime.now();
    }
    @Override
    public Collection<? extends GrantedAuthority> getAuthorities() {
        List<GrantedAuthority> authorities = new ArrayList<>();
        authorities.add(new SimpleGrantedAuthority("ROLE_USER"));
        if (this.admin) {
            authorities.add(new SimpleGrantedAuthority("ROLE_ADMIN"));
        }
        if (this.seller) {
            authorities.add(new SimpleGrantedAuthority("ROLE_SELLER"));
        }
        return authorities;
    }

    /**
     * Establece la contraseña del usuario cifrándola con BCrypt.
     * Hibernate accede por campo, así que este método no se invoca al cargar desde la BD
     * y el hash almacenado no se vuelve a cifrar.
     * @param rawPassword Contraseña en texto plano.
     */
    public void setPassword(String rawPassword) {
        this.password = PASSWORD_ENCODER.encode(rawPassword);
    }

    public void incrementPasswordVersion() {
        this.passwordVersion++;
    }
}
