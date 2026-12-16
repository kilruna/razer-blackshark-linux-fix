"""Regression tests for the observed BlackShark HID exchange. No hardware I/O."""
import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

FIX = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'razer-blackshark-fix'))
ACK = bytes.fromhex('02 0d 50 49 01 c0 07 f3 7a 00 03 00 11 81 19').ljust(64, b'\0')
OTHER = bytes.fromhex('02 0d 50 49 01 c0 ba fa 7a 00 03 00 11 f2 10').ljust(64, b'\0')
PC = bytes.fromhex('02 80 07 00 00 50 41 11 01 02 19 00').ljust(64, b'\0')


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.device = Mock()
        self.device.write.return_value = 64

    def test_single_write_and_matching_reply(self):
        self.device.read.side_effect = [OTHER, ACK]
        with patch('select.select', return_value=([self.device], [], [])):
            FIX['exchange'](self.device)
        self.device.write.assert_called_once_with(PC)
        self.assertEqual(self.device.read.call_count, 2)

    def test_reject_truncated_wrong_sequence_and_stale_padding(self):
        for data in (ACK[:14], ACK[:13] + b'\x82' + ACK[14:],
                     OTHER[:15] + ACK[:15], ACK[:1] + b'\x01' + ACK[2:]):
            self.assertFalse(FIX['acknowledged'](data))

    def test_timeout_without_retry(self):
        with patch('select.select', return_value=([], [], [])):
            with self.assertRaisesRegex(RuntimeError, 'No matching acknowledgement'):
                FIX['exchange'](self.device)
        self.device.write.assert_called_once_with(PC)

    def test_short_write(self):
        self.device.write.return_value = 12
        with self.assertRaisesRegex(RuntimeError, 'Incomplete'):
            FIX['exchange'](self.device)
        self.device.write.assert_called_once_with(PC)
        self.device.read.assert_not_called()

    def test_disconnect(self):
        self.device.read.return_value = b''
        with patch('select.select', return_value=([self.device], [], [])):
            with self.assertRaisesRegex(RuntimeError, 'disconnected'):
                FIX['exchange'](self.device)

    def test_ambiguous_device(self):
        for devices in ([], ['a', 'b']):
            with self.assertRaises(RuntimeError):
                FIX['unique'](devices, 'receiver')

    def test_check_does_not_elevate_or_send(self):
        simulated = Mock(return_value=(Path('hidraw123'), '42'))
        sender = Mock()
        with patch.dict(FIX['main'].__globals__, identify=simulated, send_once=sender), \
                patch.object(sys, 'argv', ['fix', '--check']), \
                patch('subprocess.run') as elevate, patch('builtins.print'):
            FIX['main']()
        simulated.assert_called_once()
        sender.assert_not_called()
        elevate.assert_not_called()


if __name__ == '__main__':
    unittest.main()
