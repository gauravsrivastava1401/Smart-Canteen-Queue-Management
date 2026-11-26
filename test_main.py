import os
import tempfile
import unittest
from unittest.mock import patch
import main

class SmartCanteenTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_path = os.path.join(self.temp_dir.name, 'canteen_orders.csv')
        self.path_patch = patch.object(main, 'DATA_FILE', self.data_path)
        self.path_patch.start()
        self.orders = []

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_add_order_and_unique_id(self):
        first, error = main.add_order_record(self.orders, 'Gaurav', 'Burger', 1)
        self.assertEqual(error, '')
        self.assertEqual(first['order_id'], 1)
        self.assertEqual(first['wait'], 10)
        second, error = main.add_order_record(self.orders, 'Piyush', 'Tea', 2)
        self.assertEqual(error, '')
        self.assertEqual(second['order_id'], 2)
        self.assertEqual(second['wait'], 16)

    def test_reject_invalid_order(self):
        order, error = main.add_order_record(self.orders, '', 'Tea', 1)
        self.assertIsNone(order)
        self.assertNotEqual(error, '')
        order, error = main.add_order_record(self.orders, 'A', 'Tea', 0)
        self.assertIsNone(order)
        self.assertNotEqual(error, '')

    def test_queue_waiting_time(self):
        pending = [
            {'item': 'burger', 'quantity': 1},
            {'item': 'tea', 'quantity': 2},
            {'item': 'pizza', 'quantity': 1},
        ]
        self.assertEqual(main.calculate_waiting_time(pending, 1), 10)
        self.assertEqual(main.calculate_waiting_time(pending, 2), 16)
        self.assertEqual(main.calculate_waiting_time(pending, 3), 31)

    def test_reject_food_not_on_menu(self):
        order, error = main.add_order_record(self.orders, 'A', 'Sandwich', 1)
        self.assertIsNone(order)
        self.assertNotEqual(error, '')

    def test_serve_next_is_fifo(self):
        first, _ = main.add_order_record(self.orders, 'A', 'Tea', 1)
        second, _ = main.add_order_record(self.orders, 'B', 'Hot Coffee', 1)
        served, error = main.serve_next_order_record(self.orders)
        self.assertEqual(error, '')
        self.assertEqual(served['order_id'], first['order_id'])
        self.assertEqual(served['status'], 'Completed')
        self.assertEqual(second['status'], 'Pending')

    def test_cancel_pending_only(self):
        order, _ = main.add_order_record(self.orders, 'A', 'Tea', 1)
        success, _ = main.cancel_order_record(self.orders, order['order_id'])
        self.assertTrue(success)
        self.assertEqual(order['status'], 'Cancelled')
        success, _ = main.cancel_order_record(self.orders, order['order_id'])
        self.assertFalse(success)

    def test_csv_persistence(self):
        main.add_order_record(self.orders, 'A', 'Burger', 2)
        loaded = main.load_orders()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]['name'], 'A')
        self.assertEqual(loaded[0]['quantity'], 2)

    def test_summary_thresholds(self):
        for index in range(5):
            main.add_order_record(self.orders, f'Student{index}', 'Samosa', 1)
        summary = main.get_queue_summary(self.orders)
        self.assertEqual(summary['pending'], 5)
        self.assertEqual(summary['queue_level'], 'HIGH')
        main.cancel_order_record(self.orders, 5)
        summary = main.get_queue_summary(self.orders)
        self.assertEqual(summary['pending'], 4)
        self.assertEqual(summary['queue_level'], 'MODERATE')

    def test_missing_order(self):
        success, message = main.cancel_order_record(self.orders, 999)
        self.assertFalse(success)
        self.assertEqual(message, 'Order not found.')

if __name__ == '__main__':
    unittest.main(verbosity=2)
