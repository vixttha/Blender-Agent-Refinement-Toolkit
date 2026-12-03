# Validation and audit workflow

1. Freeze the exact candidate SHA and acceptance matrix.
2. Run static checks and source-level tests.
3. Run real Blender import/export and reopen checks on public runners where applicable.
4. Run independent interchange-format validation.
5. Test malformed inputs, missing resources, unsupported features and negative paths.
6. Capture reproducible static and animation views.
7. Perform visual review and record defects separately from automated results.
8. Conduct a solo Internal Auditor review, clearly identifying it as solo.
9. Return exact candidate SHA, workflow/job links, artifacts, hashes, limitations and recommendation.
10. Stop before merge/release until separately authorized.
