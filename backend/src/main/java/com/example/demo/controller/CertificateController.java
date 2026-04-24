package com.example.demo.controller;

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
