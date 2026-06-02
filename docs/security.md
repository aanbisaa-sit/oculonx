# Security Hardening Checklist

## Network Security

- [ ] Use TLS/SSL for all connections (nginx reverse proxy)
- [ ] Change default `secret_key` in configuration
- [ ] Restrict API access with authentication
- [ ] Use firewall to limit port exposure
- [ ] Disable debug mode in production

## Authentication

- [ ] Enable JWT authentication for API endpoints
- [ ] Use strong passwords for SMTP credentials
- [ ] Rotate API keys regularly
- [ ] Limit failed login attempts

## Data Protection

- [ ] Encrypt recordings at rest
- [ ] Set recording retention policy
- [ ] Secure database credentials
- [ ] Use environment variables for secrets
- [ ] Regular backups of event database

## Camera Security

- [ ] Change default camera passwords
- [ ] Use VLAN isolation for camera network
- [ ] Disable unused camera services (Telnet, FTP)
- [ ] Keep camera firmware updated
- [ ] Use RTSP over TLS where supported

## Docker Security

- [ ] Run containers as non-root user
- [ ] Use read-only filesystem where possible
- [ ] Limit container resources (CPU, memory)
- [ ] Scan images for vulnerabilities
- [ ] Keep base images updated

## Monitoring

- [ ] Enable audit logging
- [ ] Monitor system resource usage
- [ ] Set up alerting for system failures
- [ ] Regular security assessments
- [ ] Monitor for unauthorized access attempts
