package com.capstone.usermanagement.service;

import com.capstone.usermanagement.dto.RegisterRequest;

public interface AuthService {

    String register(RegisterRequest request);

}