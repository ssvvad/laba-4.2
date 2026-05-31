#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include <stdexcept>
#include <vector>

namespace py = pybind11;


class SinglyLinkedListDyn {
 public:
  SinglyLinkedListDyn() = default;

  // деструктор вызывается при уничтожении объекта (когда Python-объект тоже умирает).
  // мы должны освободить всю динамическую память узлов, иначе будет утечка.
  ~SinglyLinkedListDyn() { clear(); }

  // Копирование запрещаем, потому что копирование списка с "сырыми" указателями
  // без аккуратной реализации приведёт к двойному delete или утечкам.
  SinglyLinkedListDyn(const SinglyLinkedListDyn&) = delete;
  SinglyLinkedListDyn& operator=(const SinglyLinkedListDyn&) = delete;

  void clear() {
    // проходим по списку и удаляем узлы по одному.
    // `cur` хранит текущий узел, `next` — следующий (чтобы не потерять цепочку).
    Node* cur = head_;
    while (cur) {
      Node* next = cur->next;
      delete cur;
      cur = next;
    }
    head_ = nullptr;
    tail_ = nullptr;
    size_ = 0;
  }

  std::size_t size() const { return size_; }

  void push_front(long long value) {
    // создаём новый узел, который указывает на старую голову.
    Node* n = new Node{value, head_};
    head_ = n;
    if (!tail_) tail_ = n;
    ++size_;
  }

  void push_back(long long value) {
    // добавление в конец если список пустой: head_=tail_=n иначе: tail_->next = n и tail_ = n
    Node* n = new Node{value, nullptr};
    if (!head_) {
      head_ = tail_ = n;
    } else {
      tail_->next = n;
      tail_ = n;
    }
    ++size_;
  }

  long long pop_front() {
    // удаление первого элемента.
    if (!head_) throw std::runtime_error("Нельзя выполнить pop_front: список пуст");
    Node* n = head_;
    long long v = n->value;
    head_ = n->next;
    if (!head_) tail_ = nullptr;
    delete n;
    --size_;
    return v;
  }

  long long pop_back() {
    // удаление последнего элемента:
    // - если 0 элементов -> ошибка
    // - если 1 элемент -> удаляем head_ и обнуляем указатели
    // - иначе нужно найти узел "перед tail_"
    if (!head_) throw std::runtime_error("Нельзя выполнить pop_back: список пуст");
    if (head_ == tail_) {
      long long v = head_->value;
      delete head_;
      head_ = tail_ = nullptr;
      size_ = 0;
      return v;
    }
    Node* prev = head_;
    while (prev->next != tail_) prev = prev->next;
    long long v = tail_->value;
    delete tail_;
    tail_ = prev;
    tail_->next = nullptr;
    --size_;
    return v;
  }

  long long get_at(std::size_t index) const {
    // доступ по индексу в односвязном списке — O(n): надо пройти от головы.
    if (index >= size_) throw std::runtime_error("Неверный индекс: вне диапазона");
    Node* cur = head_;
    for (std::size_t i = 0; i < index; ++i) cur = cur->next;
    return cur->value;
  }

  void insert_at(std::size_t index, long long value) {
    // вставка:
    // - index==0 -> push_front
    // - index==size_ -> push_back
    // - иначе: находим prev и вклиниваем новый узел.
    if (index > size_) throw std::runtime_error("Неверный индекс вставки: допустимо 0..size");
    if (index == 0) return push_front(value);
    if (index == size_) return push_back(value);

    Node* prev = head_;
    for (std::size_t i = 0; i < index - 1; ++i) prev = prev->next;
    Node* n = new Node{value, prev->next};
    prev->next = n;
    ++size_;
  }

  long long remove_at(std::size_t index) {
    // удаление:
    // - index==0 -> pop_front
    // - index==size_-1 -> pop_back
    // - иначе: prev->next перескакивает через удаляемый узел.
    if (index >= size_) throw std::runtime_error("Неверный индекс удаления: вне диапазона");
    if (index == 0) return pop_front();
    if (index == size_ - 1) return pop_back();

    Node* prev = head_;
    for (std::size_t i = 0; i < index - 1; ++i) prev = prev->next;
    Node* n = prev->next;
    long long v = n->value;
    prev->next = n->next;
    delete n;
    --size_;
    return v;
  }

  long long find_first(long long value) const {
    // линейный поиск (O(n)). возвращаем индекс или -1, если не найдено.
    Node* cur = head_;
    long long idx = 0;
    while (cur) {
      if (cur->value == value) return idx;
      cur = cur->next;
      ++idx;
    }
    return -1;
  }

  std::vector<long long> to_list() const {
    // возвращаем содержимое в виде std::vector<long long>.
    // pybind11 автоматически конвертирует vector<long long> в Python list[int].
    std::vector<long long> out;
    out.reserve(size_);
    Node* cur = head_;
    while (cur) {
      out.push_back(cur->value);
      cur = cur->next;
    }
    return out;
  }

 private:
  // Узел односвязного списка: значение + указатель на следующий узел.
  struct Node {
    long long value;
    Node* next;
  };

  // head_ -> первый узел, tail_ -> последний узел.
  // если список пустой: head_ == nullptr и tail_ == nullptr.
  Node* head_ = nullptr;
  Node* tail_ = nullptr;
  std::size_t size_ = 0;
};

PYBIND11_MODULE(sll_dyn, m) {
  // этот блок "экспортирует" C++ класс в Python как модуль `sll_dyn`.
  // после сборки вы сможете сделать в Python: `import sll_dyn; sll_dyn.SinglyLinkedList()`.
  m.doc() = "Singly linked list backend (dynamic nodes)";
  py::class_<SinglyLinkedListDyn>(m, "SinglyLinkedList")
      .def(py::init<>())
      .def("clear", &SinglyLinkedListDyn::clear)
      .def("size", &SinglyLinkedListDyn::size)
      .def("push_front", &SinglyLinkedListDyn::push_front)
      .def("push_back", &SinglyLinkedListDyn::push_back)
      .def("pop_front", &SinglyLinkedListDyn::pop_front)
      .def("pop_back", &SinglyLinkedListDyn::pop_back)
      .def("insert_at", &SinglyLinkedListDyn::insert_at)
      .def("remove_at", &SinglyLinkedListDyn::remove_at)
      .def("get_at", &SinglyLinkedListDyn::get_at)
      .def("find_first", &SinglyLinkedListDyn::find_first)
      .def("to_list", &SinglyLinkedListDyn::to_list);
}

