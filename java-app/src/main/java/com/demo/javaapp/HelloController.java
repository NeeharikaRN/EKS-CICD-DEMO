package com.demo.javaapp;

import java.net.InetAddress;
import java.net.UnknownHostException;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HelloController {

    // Change this value (v1 -> v2) during the demo to show a rolling update
    static final String VERSION = "v1";

    @GetMapping("/")
    public Map<String, String> home() {
        String pod;
        try {
            pod = InetAddress.getLocalHost().getHostName();
        } catch (UnknownHostException e) {
            pod = "unknown";
        }
        return Map.of("app", "java-demo", "version", VERSION, "pod", pod);
    }

    @GetMapping("/health")
    public String health() {
        return "ok";
    }
}
