# Contributing to OculonX

We welcome contributions to OculonX! Here is how you can help.

## Getting Started

1. Fork the repository
2. Clone your fork
3. Create a feature branch: `git checkout -b feature/my-feature`
4. Install development dependencies: `pip install -r requirements.txt`
5. Make your changes
6. Run tests: `pytest tests/ -v`
7. Submit a pull request

## Code Style

- Follow PEP 8
- Use type hints for function signatures
- Write docstrings for public functions
- Format with: `black . && isort .`

## Adding Detectors

To add a new detection model:

1. Create `detectors/my_detector.py`
2. Implement `BaseDetector` interface
3. Add configuration support
4. Write tests in `tests/test_my_detector.py`
5. Update documentation

## Adding Alert Channels

To add a new notification channel:

1. Create a class with a `send(alert: dict)` method
2. Register it in `alerts/notifications.py`
3. Add configuration support
4. Update docs

## Reporting Issues

- Use GitHub Issues
- Include steps to reproduce
- Include error messages and logs
- Mention your hardware (GPU model, ROCm version)

## License

By contributing, you agree your code will be licensed under MIT.
