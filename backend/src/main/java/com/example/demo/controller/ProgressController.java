package com.example.demo.controller;

import com.example.demo.entity.Enrollment;
import com.example.demo.entity.Module;
import com.example.demo.repository.EnrollmentRepository;
import com.example.demo.repository.ModuleRepository;
import com.example.demo.security.UserDetailsImpl;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@CrossOrigin(origins = "*", maxAge = 3600)
@RestController
@RequestMapping("/api/progress")
public class ProgressController {
    @Autowired
    EnrollmentRepository enrollmentRepository;

    @Autowired
    ModuleRepository moduleRepository;

    @PostMapping("/module/{moduleId}/complete")
    public ResponseEntity<?> completeModule(@PathVariable Long moduleId) {
        UserDetailsImpl userDetails = (UserDetailsImpl) SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        Long userId = userDetails.getId();

        Module module = moduleRepository.findById(moduleId).orElseThrow();
        Long courseId = module.getCourse().getId();

        Optional<Enrollment> enrollmentOpt = enrollmentRepository.findByUserIdAndCourseId(userId, courseId);
        if (enrollmentOpt.isEmpty()) {
            return ResponseEntity.badRequest().body("Not enrolled in this course");
        }

        Enrollment enrollment = enrollmentOpt.get();
        if (!enrollment.getCompletedModuleIds().contains(moduleId)) {
            enrollment.getCompletedModuleIds().add(moduleId);
            
            // Recalculate progress
            long totalModules = moduleRepository.findByCourseId(courseId).size();
            int progress = (int) (((double) enrollment.getCompletedModuleIds().size() / totalModules) * 100);
            enrollment.setProgress(progress);
            
            enrollmentRepository.save(enrollment);
        }

        return ResponseEntity.ok(enrollment);
    }

    @GetMapping("/course/{courseId}")
    public ResponseEntity<?> getProgress(@PathVariable Long courseId) {
        UserDetailsImpl userDetails = (UserDetailsImpl) SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        Long userId = userDetails.getId();

        return enrollmentRepository.findByUserIdAndCourseId(userId, courseId)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }
}
