"""Dependency-free regression tests for the actual ported filesystem services."""
import tempfile
import unittest
from pathlib import Path
from portadesk.services.module_scanner import ModuleScanner, ScanCancelled
from portadesk.services.config_service import ConfigService
from portadesk.services.project_registry import ProjectRegistry
from portadesk.services.file_io import install_new_file_from_temp, FileStateChangedError, read_regular_file

class SourceTests(unittest.TestCase):
    def test_pdf_only_and_ignored_folders(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'a.PDF').write_bytes(b'pdf'); (root/'a.md').write_text('not pdf')
            (root/'empty').mkdir(); (root/'.git').mkdir(); (root/'.git'/'hidden.pdf').write_bytes(b'pdf')
            (root/'excluded').mkdir(); (root/'excluded'/'hidden.pdf').write_bytes(b'pdf')
            (root/'.portadesk-ignore').write_text('excluded\n')
            snapshot=ModuleScanner(root).scan_snapshot()
            self.assertEqual([m.filename for m in snapshot.modules],['a.PDF'])
            self.assertIn(root/'empty',snapshot.folders)
            self.assertNotIn(root/'excluded',snapshot.folders)
    def test_cancel(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ScanCancelled):ModuleScanner(d).scan_snapshot(lambda:True)
    def test_missing_workspace_is_not_recreated(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'missing'
            with self.assertRaises(FileNotFoundError):ModuleScanner(root).scan_snapshot()
            self.assertFalse(root.exists())
    def test_registry_relink_and_state(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); a=root/'a'; b=root/'b'; c=root/'c'; a.mkdir(); b.mkdir(); c.mkdir()
            config=ConfigService(root/'config.json'); registry=ProjectRegistry(config,a)
            other=registry.add_folder(b,'Friendly label'); self.assertTrue(registry.rename(other.project_id,'Archive'))
            registry.update_state(other.project_id,{'dashboard_view':'grid','last_opened_file':str(b/'x.pdf')},save=True)
            self.assertTrue(registry.relink(other.project_id,c)); current=registry.get(other.project_id)
            self.assertEqual(current.name,'Archive');self.assertEqual(current.folder,c)
            self.assertEqual(current.state['dashboard_view'],'grid');self.assertNotIn('last_opened_file',current.state)
            self.assertTrue(registry.set_active(other.project_id)); self.assertFalse(registry.remove(other.project_id))
            reloaded=ProjectRegistry(ConfigService(root/'config.json'),a)
            self.assertEqual(reloaded.active_project.project_id,other.project_id)
    def test_exclusive_install_race(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); src=root/'tmp'; dest=root/'file.pdf'
            src.write_bytes(b'new');dest.write_bytes(b'original')
            with self.assertRaises(FileStateChangedError):install_new_file_from_temp(src,dest)
            self.assertEqual(dest.read_bytes(),b'original')
            self.assertEqual(src.read_bytes(),b'new')
    def test_exclusive_install_success(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);src=root/'tmp';dest=root/'file.pdf';src.write_bytes(b'pdf')
            install_new_file_from_temp(src,dest);self.assertEqual(dest.read_bytes(),b'pdf');self.assertFalse(src.exists())
    def test_read_exact_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'file.pdf';p.write_bytes(b'\x00%PDF\xff')
            payload,snapshot=read_regular_file(p,100)
            self.assertEqual(payload,b'\x00%PDF\xff');self.assertEqual(snapshot.state.size,6)

if __name__=='__main__':unittest.main()
