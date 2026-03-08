"""Unit tests for tool implementations."""

import unittest
from pathlib import Path
import tempfile
import shutil
import os

# Import tool functions
from tools import (
    write_code_func,
    execute_code_func,
    read_file_func,
    list_directory_func,
    save_output_func
)


class TestTools(unittest.TestCase):
    """Test cases for all tool functions."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test workspace."""
        cls.test_workspace = tempfile.mkdtemp()
        # Override config workspace for tests
        import config
        config.WORKSPACE_DIR = cls.test_workspace
        config.WORKSPACE_PATH = Path(cls.test_workspace)
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test workspace."""
        if os.path.exists(cls.test_workspace):
            shutil.rmtree(cls.test_workspace)
    
    def test_write_code_success(self):
        """Test successful code writing."""
        filepath = os.path.join(self.test_workspace, "test_script.py")
        code = "print('Hello, World!')"
        
        result = write_code_func(filepath, code, "Test script")
        
        self.assertIn("Successfully", result)
        self.assertTrue(Path(filepath).exists())
        self.assertEqual(Path(filepath).read_text(), code)
    
    def test_write_code_creates_directories(self):
        """Test that write_code creates parent directories."""
        filepath = os.path.join(self.test_workspace, "deep", "nested", "dir", "script.py")
        code = "print('test')"
        
        result = write_code_func(filepath, code)
        
        self.assertIn("Successfully", result)
        self.assertTrue(Path(filepath).exists())
    
    def test_execute_code_python_success(self):
        """Test successful Python code execution."""
        filepath = os.path.join(self.test_workspace, "hello.py")
        code = "print('Hello from Python')"
        
        write_code_func(filepath, code)
        result = execute_code_func(filepath, language="python")
        
        self.assertEqual(result["exit_code"], 0)
        self.assertIn("Hello from Python", result["stdout"])
        self.assertEqual(result["stderr"], "")
    
    def test_execute_code_timeout(self):
        """Test code execution timeout."""
        filepath = os.path.join(self.test_workspace, "infinite.py")
        code = "import time\nwhile True:\n    time.sleep(1)"
        
        write_code_func(filepath, code)
        result = execute_code_func(filepath, timeout=2)
        
        self.assertEqual(result["exit_code"], -1)
        self.assertIn("timeout", result.get("error", "").lower())
    
    def test_execute_code_file_not_found(self):
        """Test execution of non-existent file."""
        filepath = os.path.join(self.test_workspace, "nonexistent.py")
        
        result = execute_code_func(filepath)
        
        self.assertEqual(result["exit_code"], -1)
        self.assertIn("not found", result.get("error", "").lower())
    
    def test_read_file_success(self):
        """Test successful file reading."""
        filepath = os.path.join(self.test_workspace, "data.txt")
        content = "Line 1\nLine 2\nLine 3"
        
        Path(filepath).write_text(content)
        result = read_file_func(filepath)
        
        self.assertEqual(result, content)
    
    def test_read_file_max_lines(self):
        """Test reading file with line limit."""
        filepath = os.path.join(self.test_workspace, "long.txt")
        content = "\n".join([f"Line {i}" for i in range(100)])
        
        Path(filepath).write_text(content)
        result = read_file_func(filepath, max_lines=10)
        
        self.assertIn("Line 0", result)
        self.assertIn("Line 9", result)
        self.assertIn("truncated", result.lower())
    
    def test_read_file_not_found(self):
        """Test reading non-existent file."""
        filepath = os.path.join(self.test_workspace, "missing.txt")
        
        result = read_file_func(filepath)
        
        self.assertIn("not found", result.lower())
    
    def test_list_directory_success(self):
        """Test successful directory listing."""
        # Create test files
        test_dir = os.path.join(self.test_workspace, "test_dir")
        Path(test_dir).mkdir(exist_ok=True)
        Path(os.path.join(test_dir, "file1.txt")).write_text("test")
        Path(os.path.join(test_dir, "file2.py")).write_text("test")
        
        result = list_directory_func(test_dir)
        
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 2)
        names = [item["name"] for item in result]
        self.assertIn("file1.txt", names)
        self.assertIn("file2.py", names)
    
    def test_list_directory_hidden_files(self):
        """Test listing with hidden files."""
        test_dir = os.path.join(self.test_workspace, "hidden_test")
        Path(test_dir).mkdir(exist_ok=True)
        Path(os.path.join(test_dir, "visible.txt")).write_text("test")
        Path(os.path.join(test_dir, ".hidden")).write_text("test")
        
        # Without show_hidden
        result = list_directory_func(test_dir, show_hidden=False)
        names = [item["name"] for item in result]
        self.assertIn("visible.txt", names)
        self.assertNotIn(".hidden", names)
        
        # With show_hidden
        result = list_directory_func(test_dir, show_hidden=True)
        names = [item["name"] for item in result]
        self.assertIn("visible.txt", names)
        self.assertIn(".hidden", names)
    
    def test_save_output_write_mode(self):
        """Test saving output in write mode."""
        filepath = os.path.join(self.test_workspace, "output.txt")
        content = "Test output"
        
        result = save_output_func(filepath, content, mode="write")
        
        self.assertIn("Successfully", result)
        self.assertEqual(Path(filepath).read_text(), content)
    
    def test_save_output_append_mode(self):
        """Test saving output in append mode."""
        filepath = os.path.join(self.test_workspace, "append.txt")
        
        save_output_func(filepath, "First line\n", mode="write")
        save_output_func(filepath, "Second line\n", mode="append")
        
        content = Path(filepath).read_text()
        self.assertIn("First line", content)
        self.assertIn("Second line", content)


if __name__ == "__main__":
    unittest.main()
