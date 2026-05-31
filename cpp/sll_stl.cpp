#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include <forward_list>
#include <stdexcept>
#include <vector>

namespace py = pybind11;

class SinglyLinkedListStl {
 public:
  SinglyLinkedListStl() = default;

  void clear() {
    data_.clear();
    size_ = 0;
  }

  std::size_t size() const { return size_; }

  void push_front(long long value) {
    data_.push_front(value);
    ++size_;
  }

  void push_back(long long value) {
    auto it = data_.before_begin();
    for (auto next = data_.begin(); next != data_.end(); ++next) it = next;
    data_.insert_after(it, value);
    ++size_;
  }

  long long pop_front() {
    if (size_ == 0) throw std::runtime_error("Нельзя выполнить pop_front: список пуст");
    long long v = data_.front();
    data_.pop_front();
    --size_;
    return v;
  }

  long long pop_back() {
    if (size_ == 0) throw std::runtime_error("Нельзя выполнить pop_back: список пуст");
    if (size_ == 1) return pop_front();

    auto prev = data_.before_begin();
    auto cur = data_.begin();
    auto next = cur;
    ++next;
    while (next != data_.end()) {
      prev = cur;
      cur = next;
      ++next;
    }
    long long v = *cur;
    data_.erase_after(prev);
    --size_;
    return v;
  }

  long long get_at(std::size_t index) const {
    if (index >= size_) throw std::runtime_error("Неверный индекс: вне диапазона");
    auto it = data_.begin();
    for (std::size_t i = 0; i < index; ++i) ++it;
    return *it;
  }

  void insert_at(std::size_t index, long long value) {
    if (index > size_) throw std::runtime_error("Неверный индекс вставки: допустимо 0..size");
    if (index == 0) return push_front(value);

    auto prev = data_.before_begin();
    for (std::size_t i = 0; i < index; ++i) ++prev;
    data_.insert_after(prev, value);
    ++size_;
  }

  long long remove_at(std::size_t index) {
    if (index >= size_) throw std::runtime_error("Неверный индекс удаления: вне диапазона");
    if (index == 0) return pop_front();

    auto prev = data_.before_begin();
    for (std::size_t i = 0; i < index; ++i) ++prev;
    auto target = prev;
    ++target;
    long long v = *target;
    data_.erase_after(prev);
    --size_;
    return v;
  }

  long long find_first(long long value) const {
    long long idx = 0;
    for (long long x : data_) {
      if (x == value) return idx;
      ++idx;
    }
    return -1;
  }

  std::vector<long long> to_list() const {
    std::vector<long long> out;
    out.reserve(size_);
    for (long long x : data_) out.push_back(x);
    return out;
  }

 private:
  std::forward_list<long long> data_;
  std::size_t size_ = 0;
};

PYBIND11_MODULE(sll_stl, m) {
  m.doc() = "Singly linked list backend (STL forward_list)";
  py::class_<SinglyLinkedListStl>(m, "SinglyLinkedList")
      .def(py::init<>())
      .def("clear", &SinglyLinkedListStl::clear)
      .def("size", &SinglyLinkedListStl::size)
      .def("push_front", &SinglyLinkedListStl::push_front)
      .def("push_back", &SinglyLinkedListStl::push_back)
      .def("pop_front", &SinglyLinkedListStl::pop_front)
      .def("pop_back", &SinglyLinkedListStl::pop_back)
      .def("insert_at", &SinglyLinkedListStl::insert_at)
      .def("remove_at", &SinglyLinkedListStl::remove_at)
      .def("get_at", &SinglyLinkedListStl::get_at)
      .def("find_first", &SinglyLinkedListStl::find_first)
      .def("to_list", &SinglyLinkedListStl::to_list);
}

