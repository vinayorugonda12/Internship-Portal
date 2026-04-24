import os

base_dir = r"c:\Users\varsh\OneDrive\Desktop\internship portal\backend\src\main\java\com\example\demo"

business_files = {
    "controller/CourseController.java": """package com.example.demo.controller;

import com.example.demo.entity.Course;
import com.example.demo.repository.CourseRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@CrossOrigin(origins = "*", maxAge = 3600)
@RestController
@RequestMapping("/api")
public class CourseController {
    @Autowired
    CourseRepository courseRepository;

    @GetMapping("/courses")
    public List<Course> getAllCourses() {
        return courseRepository.findAll();
    }

    @GetMapping("/courses/{id}")
    public ResponseEntity<Course> getCourseById(@PathVariable Long id) {
        return courseRepository.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping("/admin/courses")
    @PreAuthorize("hasRole('ADMIN')")
    public Course createCourse(@RequestBody Course course) {
        return courseRepository.save(course);
    }

    @PutMapping("/admin/courses/{id}")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Course> updateCourse(@PathVariable Long id, @RequestBody Course courseDetails) {
        return courseRepository.findById(id).map(course -> {
            course.setTitle(courseDetails.getTitle());
            course.setDescription(courseDetails.getDescription());
            course.setDuration(courseDetails.getDuration());
            return ResponseEntity.ok(courseRepository.save(course));
        }).orElse(ResponseEntity.notFound().build());
    }

    @DeleteMapping("/admin/courses/{id}")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<?> deleteCourse(@PathVariable Long id) {
        return courseRepository.findById(id).map(course -> {
            courseRepository.delete(course);
            return ResponseEntity.ok().build();
        }).orElse(ResponseEntity.notFound().build());
    }
}
""",
    "controller/ModuleController.java": """package com.example.demo.controller;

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
""",
    "controller/EnrollmentController.java": """package com.example.demo.controller;

import com.example.demo.entity.Course;
import com.example.demo.entity.Enrollment;
import com.example.demo.entity.User;
import com.example.demo.repository.CourseRepository;
import com.example.demo.repository.EnrollmentRepository;
import com.example.demo.repository.UserRepository;
import com.example.demo.security.UserDetailsImpl;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@CrossOrigin(origins = "*", maxAge = 3600)
@RestController
@RequestMapping("/api")
public class EnrollmentController {
    @Autowired
    EnrollmentRepository enrollmentRepository;

    @Autowired
    CourseRepository courseRepository;

    @Autowired
    UserRepository userRepository;

    @PostMapping("/enrollments/course/{courseId}")
    public ResponseEntity<?> enrollCourse(@PathVariable Long courseId) {
        UserDetailsImpl userDetails = (UserDetailsImpl) SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        Long userId = userDetails.getId();

        Optional<Enrollment> existing = enrollmentRepository.findByUserIdAndCourseId(userId, courseId);
        if (existing.isPresent()) {
            return ResponseEntity.badRequest().body("Already enrolled in this course");
        }

        User user = userRepository.findById(userId).orElseThrow();
        Course course = courseRepository.findById(courseId).orElseThrow();

        Enrollment enrollment = new Enrollment();
        enrollment.setUser(user);
        enrollment.setCourse(course);
        enrollment.setProgress(0);

        return ResponseEntity.ok(enrollmentRepository.save(enrollment));
    }

    @GetMapping("/enrollments/my")
    public List<Enrollment> getMyEnrollments() {
        UserDetailsImpl userDetails = (UserDetailsImpl) SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        return enrollmentRepository.findByUserId(userDetails.getId());
    }

    @GetMapping("/admin/enrollments")
    @PreAuthorize("hasRole('ADMIN')")
    public List<Enrollment> getAllEnrollments() {
        return enrollmentRepository.findAll();
    }
}
""",
    "controller/ProgressController.java": """package com.example.demo.controller;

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
""",
    "controller/CertificateController.java": """package com.example.demo.controller;

import com.example.demo.entity.Certificate;
import com.example.demo.entity.Course;
import com.example.demo.entity.Enrollment;
import com.example.demo.entity.User;
import com.example.demo.repository.CertificateRepository;
import com.example.demo.repository.CourseRepository;
import com.example.demo.repository.EnrollmentRepository;
import com.example.demo.repository.UserRepository;
import com.example.demo.security.UserDetailsImpl;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.pdmodel.PDPage;
import org.apache.pdfbox.pdmodel.PDPageContentStream;
import org.apache.pdfbox.pdmodel.font.PDType1Font;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.io.ByteArrayOutputStream;
import java.util.Date;
import java.util.List;
import java.util.Optional;

@CrossOrigin(origins = "*", maxAge = 3600)
@RestController
@RequestMapping("/api/certificates")
public class CertificateController {

    @Autowired
    CertificateRepository certificateRepository;

    @Autowired
    EnrollmentRepository enrollmentRepository;

    @Autowired
    CourseRepository courseRepository;
    
    @Autowired
    UserRepository userRepository;

    @GetMapping("/my")
    public List<Certificate> getMyCertificates() {
        UserDetailsImpl userDetails = (UserDetailsImpl) SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        return certificateRepository.findByUserId(userDetails.getId());
    }

    @PostMapping("/generate/{courseId}")
    public ResponseEntity<?> generateCertificate(@PathVariable Long courseId) {
        UserDetailsImpl userDetails = (UserDetailsImpl) SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        Long userId = userDetails.getId();

        if (certificateRepository.existsByUserIdAndCourseId(userId, courseId)) {
            return ResponseEntity.badRequest().body("Certificate already generated");
        }

        Optional<Enrollment> enrollmentOpt = enrollmentRepository.findByUserIdAndCourseId(userId, courseId);
        if (enrollmentOpt.isEmpty() || enrollmentOpt.get().getProgress() < 100) {
            return ResponseEntity.badRequest().body("Course not fully completed");
        }

        User user = userRepository.findById(userId).orElseThrow();
        Course course = courseRepository.findById(courseId).orElseThrow();

        Certificate certificate = new Certificate();
        certificate.setUser(user);
        certificate.setCourse(course);
        certificate.setIssueDate(new Date());
        certificate.setCertificateUrl("/api/certificates/download/" + courseId);
        certificateRepository.save(certificate);

        return ResponseEntity.ok(certificate);
    }

    @GetMapping("/download/{courseId}")
    public ResponseEntity<byte[]> downloadCertificate(@PathVariable Long courseId) {
        UserDetailsImpl userDetails = (UserDetailsImpl) SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        Long userId = userDetails.getId();

        if (!certificateRepository.existsByUserIdAndCourseId(userId, courseId)) {
            return ResponseEntity.notFound().build();
        }

        User user = userRepository.findById(userId).orElseThrow();
        Course course = courseRepository.findById(courseId).orElseThrow();

        try (PDDocument document = new PDDocument()) {
            PDPage page = new PDPage();
            document.addPage(page);

            try (PDPageContentStream contentStream = new PDPageContentStream(document, page)) {
                contentStream.beginText();
                // Font fallback for newer PDFBox if PDType1Font.HELVETICA is deprecated,
                // but standard PDType1Font.HELVETICA is usually still available or we can use Standard14Fonts.FontName.HELVETICA
                contentStream.setFont(new PDType1Font(org.apache.pdfbox.pdmodel.font.Standard14Fonts.FontName.HELVETICA_BOLD), 24);
                contentStream.newLineAtOffset(100, 700);
                contentStream.showText("Certificate of Completion");
                
                contentStream.setFont(new PDType1Font(org.apache.pdfbox.pdmodel.font.Standard14Fonts.FontName.HELVETICA), 16);
                contentStream.newLineAtOffset(0, -50);
                contentStream.showText("This certifies that " + user.getName());
                
                contentStream.newLineAtOffset(0, -50);
                contentStream.showText("has successfully completed the course:");
                
                contentStream.setFont(new PDType1Font(org.apache.pdfbox.pdmodel.font.Standard14Fonts.FontName.HELVETICA_BOLD), 18);
                contentStream.newLineAtOffset(0, -30);
                contentStream.showText(course.getTitle());

                contentStream.setFont(new PDType1Font(org.apache.pdfbox.pdmodel.font.Standard14Fonts.FontName.HELVETICA), 14);
                contentStream.newLineAtOffset(0, -50);
                contentStream.showText("Date: " + new Date().toString());
                contentStream.endText();
            }

            ByteArrayOutputStream baos = new ByteArrayOutputStream();
            document.save(baos);

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_PDF);
            headers.setContentDispositionFormData("attachment", "certificate_" + courseId + ".pdf");

            return ResponseEntity.ok()
                    .headers(headers)
                    .body(baos.toByteArray());
        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.internalServerError().build();
        }
    }
}
"""
}

for filepath, content in business_files.items():
    full_path = os.path.join(base_dir, filepath)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w") as f:
        f.write(content)

print("Business controllers generated successfully.")
