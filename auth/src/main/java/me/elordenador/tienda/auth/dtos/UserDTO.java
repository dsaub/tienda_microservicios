package me.elordenador.tienda.auth.dtos;

import java.time.LocalDateTime;

public record UserDTO(
    Long id,
    String email,
    String fullname,
    String username,
    boolean admin,
    boolean seller,
    boolean enabled,
    boolean confirmed,
    LocalDateTime created_at,
    LocalDateTime updated_at,
    String locale
) {}