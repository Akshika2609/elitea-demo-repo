package com.capstone.usermanagement.service;

import com.capstone.usermanagement.dto.RegisterRequest;
import com.capstone.usermanagement.entity.User;
import com.capstone.usermanagement.repository.UserRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

@Service
public class AuthServiceImpl implements AuthService {

    @Autowired
    private UserRepository userRepository;

    @Autowired
    private PasswordEncoder passwordEncoder;

    @Override
    public String register(RegisterRequest request) {

        User user = new User();

        user.setFirstName(request.getFirstName());
        user.setLastName(request.getLastName());
        user.setEmail(request.getEmail());
        user.setPassword(passwordEncoder.encode(request.getPassword()));

        user.setRole("USER");
        user.setStatus("ACTIVE");
        user.setEmailVerified(false);

        userRepository.save(user);

        return "User Registered Successfully";
    }
}