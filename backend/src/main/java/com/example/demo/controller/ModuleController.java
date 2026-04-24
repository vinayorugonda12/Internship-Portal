package com.example.demo.controller;

import com.example.demo.entity.Course;
import com.example.demo.entity.Module;
import com.example.demo.repository.CourseRepository;
import com.example.demo.repository.ModuleRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@CrossOrigin(origins = "*", maxAge = 3600)
@RestController
@RequestMapping("/api")
public class ModuleController {
    @Autowired
    ModuleRepository moduleRepository;

    @Autowired
    CourseRepository courseRepository;

    @GetMapping("/courses/{courseId}/modules")
    public List<Module> getModulesByCourseId(@PathVariable Long courseId) {
        return moduleRepository.findByCourseId(courseId);
    }

    @PostMapping("/admin/courses/{courseId}/modules")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<?> createModule(@PathVariable Long courseId, @RequestBody Module module) {
        return courseRepository.findById(courseId).map(course -> {
            module.setCourse(course);
            return ResponseEntity.ok(moduleRepository.save(module));
        }).orElse(ResponseEntity.notFound().build());
    }

    @PutMapping("/admin/modules/{id}")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Module> updateModule(@PathVariable Long id, @RequestBody Module moduleDetails) {
        return moduleRepository.findById(id).map(module -> {
            module.setTitle(moduleDetails.getTitle());
            module.setContent(moduleDetails.getContent());
            return ResponseEntity.ok(moduleRepository.save(module));
        }).orElse(ResponseEntity.notFound().build());
    }

    @DeleteMapping("/admin/modules/{id}")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<?> deleteModule(@PathVariable Long id) {
        return moduleRepository.findById(id).map(module -> {
            moduleRepository.delete(module);
            return ResponseEntity.ok().build();
        }).orElse(ResponseEntity.notFound().build());
    }
}
